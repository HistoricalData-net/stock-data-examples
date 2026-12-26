# Historical US stock data in Python

**Did TSLA fall 67% in a day?** On August 25, 2022, Tesla began trading on a 3-for-1 split basis. Comparing consecutive raw closes gives **−66.78%**. Comparing adjusted closes gives **−0.35%**. This example shows how the same CSV can produce both numbers.

[Cite this release](CITATION.md) · [BibTeX](citation.bib) · [Version 1.0.0](https://github.com/HistoricalData-net/stock-data-examples/releases/tag/v1.0.0) · [DOI 10.5281/zenodo.25645715](https://doi.org/10.5281/zenodo.25645715)

[Download the free stock sample](https://historicaldata.net/file/stocks_sample_2022H2.zip) (10 MB) · [Stock coverage](https://historicaldata.net/stocks.html) · [Methodology](https://historicaldata.net/methodology.html)

**Using AmiBroker?** [Build and verify daily ASCII files](amibroker/). Compare raw and adjusted bars for four securities, including delisted TWTR. Added after v1.0.0.

## Reproduce the results

Download [stock_events.py](stock_events.py) and the ZIP above into the same folder. Run this command there with Python 3.10 or newer. No packages, API key or extraction are required.

```bash
python stock_events.py stocks_sample_2022H2.zip
```

The script reads three CSV members directly from the archive and checks their SHA-256 values against [the reference values](stock_events.py). It never runs code from the archive.

### 1. Use a consistent price series

For August 24–25, compute `100 × (end / start − 1)` once using `close` on both days and once using `adj_close` on both days. The raw series preserves the price per share observed at the time. For this split, the adjusted series puts both observations on a comparable share basis.

### 2. Separate regular and extended hours

TSLA has 924 recorded one-minute bars on August 25. The CSV timestamps use US Eastern time. Filter the supplied `session` field to define the research window.

| Session | Label | Recorded bars |
| --- | --- | ---: |
| Pre-market | `pre` | 317 |
| Regular | `reg` | 390 |
| After-hours | `post` | 217 |

These are observed rows for one security on one day. The script leaves missing minutes unfilled.

### 3. Preserve a delisted ticker

The July–December sample includes 83 TWTR daily observations. The last row is dated **October 27, 2022**. The filename records **October 31, 2022** as the delisting date. Using the latter as a trading date would add an observation that the file does not contain. Do not carry the last price into later sessions without an explicit treatment for the corporate event.

[Survivorship bias](https://historicaldata.net/survivorship.html) · [Stock quality report](https://historicaldata.net/stock-data-quality-report.html) · [All samples](https://historicaldata.net/samples.html)

## Tests and licensing

Run `python -m unittest -v` for offline tests with synthetic records. The [MIT license](LICENSE) covers the example code. Data is downloaded separately and remains subject to the [HistoricalData.net terms](https://historicaldata.net/terms.html#license).
