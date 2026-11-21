#!/usr/bin/env python3
"""Decode *existing* PMW-F3 LUNA byte captures. READ-ONLY: no serial/camera I/O.

The static 1.45 firmware indicates MessagePack-style encoding and a chunking
stage that sends at most 63 bytes per chunk, followed by a zero-length chunk.
Wire-level framing remains unknown: candidates shown by this tool are
hypotheses until validated against a real trace.

Usage:
  python decode_luna_capture.py capture.bin
  python decode_luna_capture.py capture.csv --format csv --column Data
  python decode_luna_capture.py --selftest

Requires: pip install msgpack
"""
import argparse,csv,json,re,sys
from pathlib import Path
try:
    import msgpack
except ImportError:
    raise SystemExit('Missing dependency: python -m pip install msgpack')

def _normalize(x):
    if isinstance(x,bytes):
        try:return x.decode('utf-8')
        except UnicodeError:return {'hex':x.hex()}
    if isinstance(x,dict):return {str(_normalize(k)):_normalize(v) for k,v in x.items()}
    if isinstance(x,list):return [_normalize(v) for v in x]
    return x

def unpack_exact(bs):
    try:
        return _normalize(msgpack.unpackb(bs,raw=False,strict_map_key=False,unicode_errors='replace'))
    except Exception:return None

def find_msgpack_substreams(data,min_length=5,limit=40):
    # Loose recovery for unknown outer frames. False positives likely.
    candidates=[]
    for start in range(len(data)):
        marker=data[start]
        # Prefixes typical for arrays, maps, text: don't claim all are packets.
        if not ((0x80<=marker<=0xBF) or marker in (0xDC,0xDD,0xDE,0xDF,0xD9,0xDA,0xDB)):
            continue
        unpacker=msgpack.Unpacker(raw=False,strict_map_key=False,max_buffer_size=1024*1024)
        unpacker.feed(data[start:start+4096])
        try:
            obj=next(unpacker)
            size=unpacker.tell()
            if size>=min_length and isinstance(obj,(dict,list,str,bytes)):
                candidates.append(dict(start_byte=start,length=size,decoded=_normalize(obj),method='unframed MsgPack candidate (not wire-validated)'))
                if len(candidates)>=limit:break
        except (StopIteration, ValueError,TypeError,OverflowError,Exception):pass
    return candidates

def find_len63_chunked(data,limit=100):
    """Scan byte stream for [length][body] sequences; 0 length terminates a packet.

    The source code shows an internal 63-byte slicing routine. It does not
    establish that a physical capture necessarily exposes this exact framing.
    """
    results=[]
    for start in range(len(data)):
        pos=start
        chunks=[]
        for _ in range(32):
            if pos>=len(data):break
            ln=data[pos]
            if ln>63:break
            pos+=1
            if ln==0:
                if not chunks:break
                merged=b''.join(chunks)
                decoded=unpack_exact(merged)
                if decoded is not None:
                    results.append(dict(start_byte=start,end_byte=pos,chunks=[len(x) for x in chunks],encoded_hex=merged.hex(),decoded=decoded,method='possible length<=63 chunks + 0 terminator'))
                break
            if pos+ln>len(data):break
            chunks.append(data[pos:pos+ln]);pos+=ln
        if len(results)>=limit:break
    return results

def from_csv(path,column,radix="hex"):
    with path.open(newline='',encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    if not rows: raise ValueError('Empty CSV')
    names=list(rows[0])
    if column is None:
        good=[k for k in names if any(q in k.casefold() for q in ('data','value','byte','hex'))]
        if not good:raise ValueError('Specify --column from: '+', '.join(names))
        column=good[-1]
    if column not in names:raise ValueError('Column not found: '+column+', available: '+', '.join(names))
    out=bytearray();bad=[]
    for n,row in enumerate(rows,2):
        text=(row[column] or '').strip().strip('"\'')
        if not text:continue
        # Supported values: 0xAF, AF, 175, or [AF]. Export one byte per row.
        text=text.strip('[]').strip()
        try:
            if text.lower().startswith('0x'):v=int(text,16)
            elif re.fullmatch(r'[0-9A-Fa-f]{1,2}',text) and radix=="hex":v=int(text,16)
            elif text.isdigit() and radix=="dec":v=int(text,10)
            else:raise ValueError('not a byte')
            if v not in range(256):raise ValueError('out of byte range')
            out.append(v)
        except ValueError:bad.append((n,text))
    if bad:raise ValueError('Unparsed CSV values: '+repr(bad[:6]))
    return bytes(out)

def analyze(data,method='raw binary'):
    return {'source':method,'captured_bytes':len(data),
            'warning':'Not a verified physical SUN-LUNA capture or proof of CBK-RGB01 activation',
            'candidate_chunked_messages':find_len63_chunked(data),
            'unframed_msgpack_candidates':find_msgpack_substreams(data)}

def selftest():
    demo=msgpack.packb({'SYNTHETIC_NOT_FROM_CAMERA':True,'mode_label':'1.5G working reference','fields':[100,101,1]},use_bin_type=True)
    buf=b''.join(bytes([len(demo[i:i+63])])+demo[i:i+63] for i in range(0,len(demo),63))+b'\x00'
    got=find_len63_chunked(buf)
    assert any(x['decoded'].get('SYNTHETIC_NOT_FROM_CAMERA') for x in got)
    assert unpack_exact(demo)['mode_label']=='1.5G working reference'
    print('PASS: synthetic MessagePack chunk assembly and decoder. Not a camera capture.')

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('capture',nargs='?',type=Path)
    p.add_argument('--format',choices=['bin','csv'],default='bin')
    p.add_argument('--column',help='CSV column with one UART-decoded byte per row')
    p.add_argument('--radix',choices=['hex','dec'],default='hex',help='Interpret bare CSV byte values as hexadecimal (default) or decimal; 0xNN is always hex')
    p.add_argument('--output',type=Path,help='Write candidate report as JSON')
    p.add_argument('--selftest',action='store_true')
    a=p.parse_args()
    if a.selftest:selftest();return
    if not a.capture:p.error('capture file required unless --selftest')
    data=a.capture.read_bytes() if a.format=='bin' else from_csv(a.capture,a.column,a.radix)
    rep=analyze(data,str(a.capture))
    report=json.dumps(rep,indent=2,ensure_ascii=False)
    if a.output:a.output.write_text(report+'\n',encoding='utf8')
    else:print(report)
    if not rep['candidate_chunked_messages']:
        print('No length-prefixed MessagePack message recovered. This does not rule out a different wire frame.',file=sys.stderr)
if __name__=='__main__':main()
