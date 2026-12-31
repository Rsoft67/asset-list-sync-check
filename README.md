# Two equipment lists, one truth

An engineering team keeps a list of its equipment. The maintenance system (CMMS) keeps another one. After a few years they no longer agree, and a work order can stay open on a valve that was renamed long ago.

This script compares the two lists with SQL (SQLite, Python standard library only) and says what kind of difference each one is:

- **renamed**: same type and same serial number, other code;
- **replaced**: same type, same place, other serial number, so a new device;
- **to confirm**: same type and place, but a serial number is empty. A person decides;
- missing in one list, or a different type, serial number or location;
- open work orders on a code that engineering does not know.

```
python sync.py example/engineering.csv example/cmms.csv example/work_orders.csv
```

The result is in [example/result.txt](example/result.txt).

## Trial

300 invented pairs of lists for each line, 600 items, with 15 renamed, 15 replaced and 30 missing on one side.

| Serial numbers empty | Renamed items found alone | Sent to a person | Not linked |
|---|---|---|---|
| 0 % | 100 % | 0 % | 0 % |
| 20 % | 80 % | 16 % | 4 % |
| 50 % | 50 % | 41 % | 9 % |

- The list to confirm is not a list of renamed items. With 20 % of empty serial numbers, about two thirds of it is something else, nearly always a replaced device. This is why the script does not decide.
- So the useful work is to fill the serial numbers first. The script cannot do better than the data.
- No wrong "renamed" in the trial, but the invented serial numbers are unique and typed without mistakes. Real ones are not always.

## Limits

- All lists are invented. I have never worked with a real CMMS or with the data of a cryogenic plant.
- Two identical devices at the same place, both without serial number, are left as missing.
- It reads files. It does not write to any database.

6 tests, run with the trial on GitHub Actions. Built with the help of an AI coding assistant.
