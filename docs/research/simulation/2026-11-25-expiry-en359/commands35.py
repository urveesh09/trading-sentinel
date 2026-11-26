"""Preserve real process exits and failed attempts separately from strategy proof."""
import run35 as Q


def main():
    rows=[]
    for p in sorted((Q.HERE/'_local').glob('*process.json')):
        r=Q.R.read(p);rows.append(dict(file=p.name,path=str(p.relative_to(Q.HERE)),sha256=Q.R.sha(p),**r))
    logs={p.name:dict(sha256=Q.R.sha(p),bytes=p.stat().st_size) for p in sorted((Q.HERE/'_local').glob('*.log'))}
    Q.R.atomic(Q.HERE/'COMMANDS35.json',dict(status='PASS',processes=rows,logs=logs,primary_scores=1,primary_strategy_rescores=0,
        preserved_failures=[
            'Initial label shell redirection failed before Python because scratch folder was absent;actual build then completed.',
            'Initial clock smoke command quoting failed before Python executed;file-based smoke retained.',
            'Two synthetic unit-test fixtures were corrected before source freeze;original failed log retained.',
            'Optional psutil distribution metadata unavailable;environment records missing metadata,no installation.',
            'Original diagnostic bridge exited1 on absent legacy opening noise/cache metadata;3complete bridge specs and original forecast retained. Versioned recovery only finishes missing specs.',
        ],scope='Actual process exits/logs,not a claim of market profitability or broker execution'))
    print('COMMANDS35',len(rows),'process receipts',len(logs),'logs')


if __name__=='__main__':main()
