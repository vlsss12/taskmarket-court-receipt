# Internet Court × Taskmarket settlement report

This read-only command-line demo turns an official completed Internet Court record into a compact report. It shows the Taskmarket brief, each GenLayer jury ruling, the settlement transaction, and the total paid or refunded by role.

## Reproduce the demo

Requires Python 3 and curl. From this directory, run:

```sh
python3 taskmarket_case.py --court 0xfba0f27c40194a9e99b9a25fe8e6f265b65fc6f6e64bbac66ee9c7fab4d1eaf1
```

The case records two milestones on GenLayer Bradbury. The correct stock count passed. The missing receiving-bay code failed. Taskmarket paid the worker 700,000 base units and refunded the buyer 300,000 base units on Tempo testnet. One test OUSD equals 1,000,000 base units.

The sample response is in `court-demo-case.json`. The report reflects the official public index. To inspect a different completed case, replace the case ID with one from that index.

[Official Internet Court case index](https://taskmarket.internetcourt.org/completed.json) · [Taskmarket API reference](https://docs.taskmarket.dev/api/reference)
