# Tally export: layouts and sources

Ripple reads three TallyPrime reports: Bills Receivable, Bills Payable and Stock Summary, in Excel and XML. The code is `backend/app/records/tally.py`.

**Not yet tested on a real factory's file.** The XML layouts come from public captures of TallyPrime. The Excel layout comes from another project's reader and from guides.

## XML

- Bills: `BILLFIXED` (`BILLDATE`, `BILLREF`, `BILLPARTY`), then `BILLCL`, `BILLDUE`, `BILLOVERDUE` beside it. Receivables are minus, payables plus. The opposite sign is an advance or a credit note.
- Stock: `DSPACCNAME` > `DSPDISPNAME`, then `DSPSTKINFO` > `DSPSTKCL` (`DSPCLQTY`, `DSPCLRATE`, `DSPCLAMTA`). Stock held is minus. Group lines have a value but no quantity.
- Files are UTF-8, or UTF-16 without a byte order mark. Years have two digits. Some contain character references that XML does not allow.

Sources: [Tally sample XML](https://help.tallysolutions.com/sample-xml/), [Export data in Tally](https://help.tallysolutions.com/export-data-in-tally/), [public TallyPrime captures and parser, ComplyEaze/bridge](https://github.com/ComplyEaze/bridge) (`src-tauri/crates/bridge-tally-protocol/tests/fixtures`).

## Excel

- Bills: company name, period, then Date, Ref. No., Party's Name, Pending Amount, Due on, Overdue by days. The headings can take two lines. A party's name can stand on its own line.
- Stock: Particulars, Quantity, Rate, Value.

- One report is one sheet. Rows on any other sheet are listed as not read, with the sheet number, and nothing is treated as settled because of them.
- Text over 500 characters in one cell is cut. An amount or quantity over 60 characters is refused with a reason.

Sources: [ERP 9 receivables fields](https://help.tallysolutions.com/docs/te9rel61/Reports/MIS_Reports/display_receivables.htm), [Dashboard_ reader](https://github.com/Keerthana040/Dashboard_), [stock reader](https://github.com/TinksJain/Viewer), [fundreap guide](https://fundreap.com/guides/tally-outstanding-report), [creditouch guide](https://creditouch.ai/blog/export-receivables-from-tally).
