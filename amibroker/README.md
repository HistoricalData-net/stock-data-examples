# Import US daily stock bars into AmiBroker

Use the free 2022 H2 stock sample to examine a stock split and a delisting. The converter produces two ASCII files with separate local symbols so a raw price cannot silently replace an adjusted price. The template follows the [AmiBroker ASCII import guide](https://www.amibroker.com/guide/d_ascii.html).

## Build and verify the files

Download the [stock sample ZIP](https://historicaldata.net/file/stocks_sample_2022H2.zip). Run in this directory with Python 3.10 or newer and a new output folder. No third-party packages are required.

~~~bash
python -m unittest -v
python export_daily.py /path/to/stocks_sample_2022H2.zip daily
python verify_daily.py /path/to/stocks_sample_2022H2.zip daily
~~~

[export_daily.py](export_daily.py) pins the SHA-256 of each input file. It checks OHLC consistency, missing values, alias collisions and duplicate or unordered dates before writing. [verify_daily.py](verify_daily.py) independently reads both files and compares all 928 output rows with their source fields. This verifies the ASCII output and expected template settings. The desktop import still needs a local check in AmiBroker.

| History | Raw symbol | Adjusted symbol | Bars per file | Last session |
| --- | --- | --- | ---: | --- |
| Tesla | TSLA22R | TSLA22A | 127 | 2022-12-30 |
| Coca-Cola | KO22R | KO22A | 127 | 2022-12-30 |
| SPY | SPY22R | SPY22A | 127 | 2022-12-30 |
| Twitter | TWTR22R | TWTR22A | 83 | 2022-10-27 |
| **Total** | | | **464** | |

The aliases belong to this exercise. Each full filename maps to one history. If a symbol was reused, give each history a distinct alias. [The synthetic test](test_export_daily.py) checks this case with two XYZ histories.

## Import into an empty daily database

1. Create a disposable local database with a daily base interval. Keep this exercise separate from your working database.
2. Place [hdn.format](hdn.format) in the `Formats` directory of AmiBroker’s working folder. Back up `import.types` there, then append the following line once and keep the existing entries.

   ~~~text
   HDN Daily (*.csv)|*.csv|hdn.format
   ~~~

3. In **File → Import ASCII**, choose **HDN Daily** and select `daily/raw.csv`. Check the import log and the four R symbols. Repeat for `daily/adjusted.csv` and the four A symbols. The template skips the header, uses comma separation and automatically adds each alias.
4. Check the eight aliases, row counts and dates above. The field order is ticker, YYYYMMDD, open, high, low, close, volume. Use the generated CSVs with this template. The original files have a different layout.

## Two quick checks

- Compare the August 24 and 25 closes of TSLA22R and TSLA22A. The raw change is about −66.78%, while the adjusted change is about −0.35% across the 3-for-1 split. Avoid applying a second adjustment.
- Both TWTR series end on October 27. October 31 is the delisting date in the filename. Adding a bar on that date would create a fictitious observation.

`raw.csv` uses the original OHLC and volume. `adjusted.csv` uses all five `adj_` fields, preserving fractional adjusted volume in the text. Check the precision displayed by your software. Corporate actions, VWAP and intraday data are outside this template.

This independent sample exercise was added after v1.0.0. The [MIT license](../LICENSE) covers the code. [Data terms](https://historicaldata.net/terms.html#license) apply separately.
