import warnings; warnings.filterwarnings('ignore')
from exam import *
K=panel(Market('prod')); K=K[(K.date>='2025-06-25')]; K5=K[K.value>=3*CR]; e=pd.read_pickle('elig.pkl'); T=sorted(set(K5.ticker)|set(e[e.value>=3*CR].ticker.astype(str))); open('fetch.txt','w').write('\n'.join(T)); print('stocks to fetch',len(T))
