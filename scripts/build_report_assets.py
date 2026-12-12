"""Regenerate LaTeX tables and figures from the pinned local research outputs."""

from pathlib import Path
import json
import hashlib
import importlib.metadata
import os
import shutil
import tempfile

os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'spy-report-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / 'data' / 'processed'
GENERATED = ROOT / 'report' / 'generated'
FIGURES = ROOT / 'report' / 'figures'


def write_rows(name, rows):
    (GENERATED / name).write_text('\n'.join(' & '.join(row) + r' \\' for row in rows) + '\n')


def build_analysis_assets(returns, comparison, summary, assumptions):
    """Describe the fixed sample without treating contracts as independent trials."""
    assert np.allclose(comparison.error, comparison.model_price-comparison.market_midpoint)
    assert np.allclose(comparison.absolute_error, comparison.error.abs())
    indexed = summary.set_index('window')
    latest = returns.tail(252).log_return
    recent, earlier = latest.tail(21), latest.iloc[:-21]
    total_ss = ((latest-latest.mean())**2).sum()
    recent_ss = ((recent-recent.mean())**2).sum()
    earlier_ss = ((earlier-earlier.mean())**2).sum()
    between_ss = len(recent)*(recent.mean()-latest.mean())**2 + len(earlier)*(earlier.mean()-latest.mean())**2
    assert np.isclose(total_ss, recent_ss+earlier_ss+between_ss)
    recent_records = returns.tail(21).copy()
    recent_records['ss_share'] = (recent_records.log_return-recent.mean())**2/recent_ss
    largest = recent_records.loc[recent_records.ss_share.idxmax()]
    sensitivity = []
    for short, long in ((21,63),(63,126),(126,252)):
        left = comparison.loc[comparison.window.eq(short)].set_index('strike')
        right = comparison.loc[comparison.window.eq(long)].set_index('strike')
        change_pp = (indexed.loc[short,'annualized_volatility']-indexed.loc[long,'annualized_volatility'])*100
        average_change = (left.model_price-right.model_price).mean()
        sensitivity.append({
            'short':short, 'long':long, 'volatility_change_pp':float(change_pp),
            'average_price_change':float(average_change),
            'price_change_per_volatility_pp':float(average_change/change_pp),
            'mae_reduction_percent':float((1-indexed.loc[long,'MAE']/indexed.loc[short,'MAE'])*100),
        })
    write_rows('sensitivity_rows.tex', [
        [f'{x["short"]} to {x["long"]}',f'{x["volatility_change_pp"]:.4f}',f'{x["average_price_change"]:.4f}',
         f'{x["price_change_per_volatility_pp"]:.4f}',f'{x["mae_reduction_percent"]:.2f}\\%'] for x in sensitivity
    ])
    best = comparison.loc[comparison.window.eq(252)].sort_values('strike').copy()
    best['outside_gap'] = np.maximum.reduce([best.bid-best.model_price,best.model_price-best.ask,np.zeros(len(best))])
    best['gap_in_spreads'] = best.outside_gap/(best.ask-best.bid)
    assert best.outside_gap.gt(0).all()
    write_rows('spread_error_rows.tex', [
        [f'{x.strike:.0f}',f'{x.model_price:.4f}',f'{x.market_midpoint:.3f}',f'{x.error:+.4f}',
         f'{x.outside_gap:.4f}',f'{x.gap_in_spreads:.2f}'] for x in best.itertuples()
    ])
    mse_parts = []
    for w, g in comparison.groupby('window'):
        mse = (g.error**2).mean()
        mean_squared = g.error.mean()**2
        centered_mse = ((g.error-g.error.mean())**2).mean()
        assert np.isclose(mse,mean_squared+centered_mse)
        mse_parts.append({'window':int(w),'mean_error_squared':float(mean_squared),'centered_error_variance':float(centered_mse),'mse':float(mse),'level_share_percent':float(mean_squared/mse*100)})
    write_rows('error_decomposition_rows.tex', [
        [str(x['window']),f'{x["mean_error_squared"]:.6f}',f'{x["centered_error_variance"]:.6f}',f'{x["level_share_percent"]:.2f}\\%'] for x in mse_parts
    ])
    omissions = []
    for strike in best.strike:
        means = comparison.loc[comparison.strike.ne(strike)].groupby('window').absolute_error.mean()
        omissions.append({'omitted_strike':float(strike),'best_window':int(means.idxmin()),'mae_252':float(means.loc[252])})
    assert all(x['best_window']==252 for x in omissions)
    winners = comparison.loc[comparison.groupby('strike').absolute_error.idxmin(),['strike','window']]
    market_slope = (best.market_midpoint.iloc[0]-best.market_midpoint.iloc[-1])/6
    model_slope = (best.model_price.iloc[0]-best.model_price.iloc[-1])/6
    report = {
        'package_versions':{name:importlib.metadata.version(name) for name in ('numpy','pandas','scipy')},
        'input_sha256':{name:hashlib.sha256((PROCESSED/name).read_bytes()).hexdigest() for name in ('spy_daily_returns.csv','spy_option_pricing_comparison.csv','spy_option_pricing_summary.csv')},
        'recent_within_share_percent':float(100*recent_ss/total_ss),
        'earlier_within_share_percent':float(100*earlier_ss/total_ss),
        'between_means_share_percent':float(100*between_ss/total_ss),
        'largest_recent_ss_date':largest.Date.date().isoformat(),
        'largest_recent_return':float(largest.log_return),
        'largest_recent_ss_share_percent':float(largest.ss_share*100),
        'volatility_ratio_21_to_252':float(indexed.loc[21,'annualized_volatility']/indexed.loc[252,'annualized_volatility']),
        'mae_reduction_21_to_252_percent':float(100*(1-indexed.loc[252,'MAE']/indexed.loc[21,'MAE'])),
        'window_sensitivity':sensitivity,'error_decomposition':mse_parts,'leave_one_strike_out':omissions,
        'per_strike_winners':winners.to_dict('records'),
        'average_strike_decline_market':float(market_slope),'average_strike_decline_model_252':float(model_slope),
        'minimum_spread_gap':float(best.outside_gap.min()),'maximum_spread_gap':float(best.outside_gap.max()),
        'interpretation':'Descriptive analysis of one fixed snapshot; omission checks are not out-of-sample validation.',
    }
    (GENERATED/'analysis_details.json').write_text(json.dumps(report,indent=2)+'\n')
    values = {
        'RecentWithinShare':f'{100*recent_ss/total_ss:.2f}',
        'BetweenMeansShare':f'{100*between_ss/total_ss:.2f}',
        'LargestRecentReturnPercent':f'{largest.log_return*100:.2f}',
        'LargestRecentContribution':f'{largest.ss_share*100:.2f}',
        'VolatilityRatio':f'{report["volatility_ratio_21_to_252"]:.4f}',
        'OverallMAEImprovement':f'{report["mae_reduction_21_to_252_percent"]:.2f}',
        'OmissionMAEMin':f'{min(x["mae_252"] for x in omissions):.4f}',
        'OmissionMAEMax':f'{max(x["mae_252"] for x in omissions):.4f}',
        'MarketStrikeSlope':f'{market_slope:.4f}','ModelStrikeSlope':f'{model_slope:.4f}',
        'MinimumSpreadGap':f'{best.outside_gap.min():.4f}',
        'MaximumSpreadGap':f'{best.outside_gap.max():.4f}',
        'RefinementMAEFraction':f'{assumptions["max_refinement_change"]/indexed.loc[252,"MAE"]*100:.2f}',
        'EndpointMAEFraction':f'{assumptions["max_15_minute_endpoint_effect"]/indexed.loc[252,"MAE"]*100:.2f}',
    }
    (GENERATED/'analysis_values.tex').write_text(''.join('\\newcommand{\\'+key+'}{'+value+'}\n' for key,value in values.items()))
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes = plt.subplots(1,2,figsize=(8,3.6))
    half_spread = (best.ask-best.bid)/2
    axes[0].fill_between(best.strike,-half_spread,half_spread,color='gray',alpha=.3,label='Bid-ask band around midpoint')
    axes[0].plot(best.strike,best.error,'o-',color='#174a70',label='252-return model error')
    axes[0].axhline(0,color='black',lw=.7)
    axes[0].set(xlabel='Strike (USD)',ylabel='Model minus midpoint (USD)',title='Direction of the remaining error')
    axes[0].legend(fontsize=7)
    axes[1].bar(best.strike.astype(int).astype(str),best.gap_in_spreads,color='#b55625')
    axes[1].set(xlabel='Strike (USD)',ylabel='Gap divided by full bid-ask spread',title='Distance outside the quoted range')
    for ax in axes: ax.grid(axis='y',alpha=.2)
    fig.tight_layout();fig.savefig(FIGURES/'spy_residual_analysis.png',dpi=180);plt.close(fig)
    fig,axes = plt.subplots(1,2,figsize=(8,3.6))
    axes[0].bar(summary.window.astype(str),summary.annualized_volatility*100,color='#174a70')
    axes[0].set(xlabel='Returns in estimation window',ylabel='Annualized volatility (%)',title='Four inputs at the same cutoff')
    colors=['#b55625' if d==largest.Date else '#174a70' for d in recent_records.Date]
    axes[1].bar(np.arange(21),100*recent_records.log_return,color=colors)
    positions=[0,5,10,15,20]
    axes[1].set_xticks(positions,[recent_records.Date.iloc[j].strftime('%m-%d') for j in positions])
    axes[1].axhline(0,color='black',lw=.7)
    axes[1].set(xlabel='Trading date in 2026',ylabel='Daily log return (%)',title='Latest 21 daily returns')
    for ax in axes: ax.grid(axis='y',alpha=.2)
    fig.tight_layout();fig.savefig(FIGURES/'spy_volatility_analysis.png',dpi=180);plt.close(fig)


def main():
    GENERATED.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    prices = pd.read_csv(PROCESSED / 'spy_prices_clean.csv', parse_dates=['Date'])
    returns = pd.read_csv(PROCESSED / 'spy_daily_returns.csv', parse_dates=['Date'])
    returns = returns.sort_values('Date').loc[lambda x: x.Date.le('2026-11-12')]
    r = returns.log_return
    if len(r) != 508 or not np.isfinite(r).all() or returns.Date.duplicated().any():
        raise ValueError('Expected the pinned 508 finite daily returns through November 12.')
    summary = pd.read_csv(PROCESSED / 'spy_option_pricing_summary.csv')
    comparison = pd.read_csv(PROCESSED / 'spy_option_pricing_comparison.csv')
    quotes = pd.read_csv(PROCESSED / 'spy_options_selected_calls.csv')
    assumptions = json.loads((PROCESSED / 'spy_pricing_assumptions.json').read_text())
    if assumptions['snapshot_timestamp'] != '2026-11-13T14:45:00-05:00':
        raise ValueError('This report is pinned to the November 13, 2026 snapshot.')
    if returns.Date.max() != pd.Timestamp('2026-11-12'):
        raise ValueError('Unexpected historical cutoff.')
    if len(comparison) != 28 or set(comparison.window) != {21, 63, 126, 252}:
        raise ValueError('Expected seven calls valued with four volatility windows.')
    # Recheck all reported fit statistics against their underlying observations.
    for row in summary.itertuples():
        group = comparison.loc[comparison.window.eq(row.window)]
        errors = group.model_price - group.market_midpoint
        assert len(group) == 7
        assert np.isclose(errors.abs().mean(), row.MAE)
        assert np.isclose(errors.mean(), row.mean_error)
        assert np.isclose(np.sqrt((errors**2).mean()), row.RMSE)
        assert np.isclose(r.tail(row.window).std(ddof=1) * np.sqrt(252), row.annualized_volatility)
    write_rows('volatility_rows.tex', [
        [str(w), returns.tail(w).Date.iloc[0].strftime('%Y-%m-%d'),
         f'{r.tail(w).mean():.6f}', f'{r.tail(w).std(ddof=1):.6f}',
         f'{r.tail(w).std(ddof=1) * np.sqrt(252) * 100:.2f}\\%']
        for w in (21, 63, 126, 252)
    ])
    write_rows('summary_rows.tex', [
        [str(x.window), f'{x.annualized_volatility * 100:.2f}\\%',
         f'{x.MAE:.4f}', f'{x.mean_error:+.4f}', f'{x.RMSE:.4f}',
         f'{x.inside_spread_fraction * 100:.0f}\\%'] for x in summary.itertuples()
    ])
    pivot = comparison.pivot(index='strike', columns='window', values='model_price')
    write_rows('comparison_rows.tex', [
        [f'{q.strike:.0f}', f'{q.bid:.3f}', f'{q.ask:.3f}', f'{q.midpoint:.3f}']
        + [f'{pivot.loc[q.strike, w]:.4f}' for w in (21, 63, 126, 252)]
        for q in quotes.sort_values('strike').itertuples()
    ])
    best = comparison.loc[comparison.window.eq(252)].sort_values('strike')
    write_rows('best_error_rows.tex', [
        [f'{x.strike:.0f}', f'{x.model_price:.4f}', f'{x.market_midpoint:.3f}',
         f'{x.error:+.4f}', f'{x.absolute_error:.4f}'] for x in best.itertuples()
    ])
    tree_rows = []
    dt = assumptions['T_years'] / assumptions['tree_steps']
    for x in summary.itertuples():
        u = np.exp(x.annualized_volatility * np.sqrt(dt))
        d = 1 / u
        q = (np.exp(assumptions['rate_approximation'] * dt) - d) / (u-d)
        tree_rows.append([str(x.window), f'{u:.8f}', f'{d:.8f}', f'{q:.8f}'])
    write_rows('tree_rows.tex', tree_rows)
    recent, earlier = r.tail(21), r.tail(252).iloc[:-21]
    values = {
        'PriceCount': str(len(prices)), 'ReturnCount': str(len(r)),
        'RecentAnnualVol': f'{recent.std(ddof=1)*np.sqrt(252)*100:.2f}',
        'EarlierAnnualVol': f'{earlier.std(ddof=1)*np.sqrt(252)*100:.2f}',
        'ObservedVarianceRatio': f'{recent.var(ddof=1)/earlier.var(ddof=1):.4f}',
        'RefinementChange': f'{assumptions["max_refinement_change"]:.6f}',
        'EndpointEffect': f'{assumptions["max_15_minute_endpoint_effect"]:.6f}',
        'FullMean': f'{r.mean():.6f}', 'FullStd': f'{r.std(ddof=1):.6f}',
        'FullMinimum': f'{r.min():.6f}', 'FullMaximum': f'{r.max():.6f}',
        'FullSkewness': f'{stats.skew(r, bias=False):.4f}',
        'FullExcessKurtosis': f'{stats.kurtosis(r, fisher=True, bias=False):.4f}',
    }
    (GENERATED / 'values.tex').write_text(''.join(
        '\\newcommand{\\'+key+'}{'+value+'}\n' for key,value in values.items()))
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True)
    axes[0].plot(prices.Date, prices['Adj Close'], color='#174a70', lw=1)
    axes[0].set(ylabel='Adjusted close (USD)', title='Historical inputs through November 12, 2026')
    axes[1].plot(returns.Date, 100*r, color='#b55625', lw=.8)
    axes[1].set(ylabel='Daily log return (%)', xlabel='Trading date')
    for ax in axes: ax.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig(FIGURES / 'spy_history_returns.png', dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.4))
    axes[0].hist(r*100, bins=40, density=True, color='#174a70', alpha=.7)
    grid = np.linspace(r.min()*100, r.max()*100, 300)
    axes[0].plot(grid, stats.norm.pdf(grid, r.mean()*100, r.std(ddof=1)*100), color='#b55625', label='Fitted normal')
    axes[0].set(xlabel='Daily log return (%)', ylabel='Density', title='Observed distribution')
    axes[0].legend(fontsize=8)
    stats.probplot(r*100, dist='norm', plot=axes[1])
    axes[1].set(title='Normal Q-Q plot', xlabel='Normal theoretical quantile', ylabel='Ordered return (%)')
    fig.tight_layout()
    fig.savefig(FIGURES / 'spy_return_distribution.png', dpi=180)
    plt.close(fig)
    shutil.copy2(ROOT / 'figures' / 'spy_option_market_comparison.png', FIGURES)
    build_analysis_assets(returns, comparison, summary, assumptions)
    print('Generated validated LaTeX tables, descriptive analyses, and five report figures.')


if __name__ == '__main__':
    main()
