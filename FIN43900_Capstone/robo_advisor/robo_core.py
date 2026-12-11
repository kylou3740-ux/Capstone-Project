"""Robo-advisor calculations. Allocation rules are deterministic; AI does not choose weights."""
from __future__ import annotations
import numpy as np
import pandas as pd

FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GS10"

def load_history():
    import io, requests
    r=requests.get(FRENCH_URL,timeout=45); r.raise_for_status()
    raw=pd.read_csv(io.BytesIO(r.content),compression='zip',skiprows=3)
    datecol=raw.columns[0]
    raw[datecol]=raw[datecol].astype(str).str.strip()
    raw=raw[raw[datecol].str.fullmatch(r'\d{6}')].copy()
    raw[datecol]=pd.to_datetime(raw[datecol],format='%Y%m')+pd.offsets.MonthEnd(0)
    raw=raw.set_index(datecol)
    raw.columns=[str(c).strip() for c in raw.columns]
    raw=raw.rename(columns={'Mkt-RF':'Mkt_RF'})
    raw=raw[['Mkt_RF','RF']].apply(pd.to_numeric,errors='coerce')/100
    fred=pd.read_csv(FRED_URL)
    fred.columns=['DATE','GS10']
    fred['DATE']=pd.to_datetime(fred.DATE)
    fred['GS10']=pd.to_numeric(fred.GS10,errors='coerce')/100
    y=fred.set_index('DATE').GS10.resample('ME').last()
    # December 1989 yield is needed to estimate January 1990 bond return.
    y0=y.shift(1); y1=y
    n=2*(10-1/12)
    safe=y1.where(y1>0)
    p=(y0/safe)*(1-(1+safe/2)**(-n))+(1+safe/2)**(-n)
    bond=p-1+y0/12
    out=pd.DataFrame(index=raw.index)
    out['stocks']=raw.Mkt_RF+raw.RF
    out['cash']=raw.RF
    out['bonds']=bond.reindex(out.index)
    out=out.loc['1990-01-31':'2025-12-31'].dropna()
    if len(out)<400: raise ValueError(f'Insufficient aligned monthly history: {len(out)} observations')
    return out

def client_allocation(age,horizon,need_years,emergency,max_loss,reaction):
    # Explicit starter policy rule; student must review/own this judgment before submission.
    if not emergency or need_years<=2 or horizon<=3: stocks=0
    elif reaction=='Sell immediately': stocks=20
    elif reaction=='Feel uncomfortable': stocks=40
    else: stocks=60 if horizon>=10 and age<60 else 50
    bonds=100-stocks
    return stocks/100,bonds/100,0.0, f"Rule: liquidity/emergency constraints first; risk reaction and horizon cap equity at {stocks:.0f}%."

def metrics(returns,weights,initial):
    r=returns[list(weights)].mul(pd.Series(weights),axis=1).sum(axis=1)
    wealth=(1+r).cumprod()
    roll=(1+r).rolling(12).apply(np.prod,raw=True)-1
    worst=roll.min(); end=roll.idxmin()
    return {'months':len(r),'start':str(r.index.min().date()),'end':str(r.index.max().date()),
      'cagr':float(wealth.iloc[-1]**(12/len(r))-1),'volatility':float(r.std(ddof=1)*np.sqrt(12)),
      'max_drawdown':float((wealth/wealth.cummax()-1).min()),'worst_12m':float(worst),
      'worst_12m_end':str(end.date()),'worst_12m_dollars':float(initial*worst),'returns':r,'wealth':wealth}

def largest_stock_share(history,max_loss,cash_share=0.0):
    for s in range(100,-1,-10):
        b=100-s-int(round(cash_share*100))
        if b<0: continue
        m=metrics(history,{'stocks':s/100,'bonds':b/100,'cash':cash_share},100000)
        if m['worst_12m']>=-max_loss: return s/100
    return None
