"""Execute the research notebooks in order using the configured local inputs."""

from pathlib import Path
import argparse
import os
import tempfile

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = (
    '00_data_processing.ipynb',
    '00_option_data_processing.ipynb',
    '01_volatility_analysis.ipynb',
    '02_option_pricing.ipynb',
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeout', type=int, default=600, help='Timeout per cell in seconds.')
    args = parser.parse_args()
    required = ('data/raw/spy_quotedata.csv', 'data/processed/spy_risk_free_rate.json')
    for name in required:
        if not (ROOT / name).exists():
            parser.error(f'Missing {name}; see data/README.md for input preparation.')
    # Keep runtime caches outside the user's notebook sources.
    cache_dir = Path(tempfile.gettempdir()) / 'spy-analysis-matplotlib'
    os.environ.setdefault('MPLCONFIGDIR', str(cache_dir))
    output_dir = ROOT / 'build' / 'notebooks'
    output_dir.mkdir(parents=True, exist_ok=True)
    for name in NOTEBOOKS:
        print(f'Executing {name}', flush=True)
        notebook = nbformat.read(ROOT / 'notebooks' / name, as_version=4)
        client = NotebookClient(
            notebook, timeout=args.timeout, kernel_name='python3',
            resources={'metadata': {'path': str(ROOT)}},
        )
        client.execute()
        nbformat.write(notebook, output_dir / name)
        print(f'Saved build/notebooks/{name}', flush=True)
    print('Analysis complete. Results: data/processed/; charts: figures/.')


if __name__ == '__main__':
    main()
