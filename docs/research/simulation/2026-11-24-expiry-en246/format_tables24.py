"""Formatting-only repair for pipe-delimited identifiers in frozen reporter's Markdown."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent

def main():
    index=json.loads((HERE/'ledger-index24.json').read_text());counts={}
    for name in ('ANATOMY24-tables.md','ANATOMY24-days.md'):
        p=HERE/name;original=p.read_text(encoding='utf-8');out=[];rows=0
        assert '\\|' not in original,'Run formatting once;preserve original'
        for line in original.splitlines():
            if line.startswith(('|EN','|REF24:')):
                parts=line.split('|');key='|'.join(parts[1:5]);assert key in index,key
                line='|'+key.replace('|','\\|')+'|'+'|'.join(parts[5:]);rows+=1
            out.append(line)
        corrected='\n'.join(out)+'\n';assert corrected.replace('\\|','|')==original
        (HERE/'_local'/('raw-'+name)).write_text(original,encoding='utf-8')
        p.write_text(corrected,encoding='utf-8');counts[name]=rows
    (HERE/'formatting24.json').write_text(json.dumps(dict(status='PASS',rows=counts,
       method='Escaped only identifier pipes;removing escapes restores frozen reporter output byte-for-byte as UTF8 text.'),indent=2)+'\n')
    print('Markdown tables formatted;financial text unchanged',counts,flush=True)

if __name__=='__main__':main()
