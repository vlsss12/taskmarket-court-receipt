"""Export public Taskmarket case metadata and any recorded evaluator verdict."""
import argparse
import json
import re
import subprocess
import sys

API = "https://api.taskmarket.dev/api/tasks"
COURT_INDEX = "https://taskmarket.internetcourt.org/completed.json"
INTERNET_COURT_ADDRESS = "0x967571c1332800d72eee2e381984155748599246"
VERDICT_FIELDS = (
    "verdictType", "verdictScore", "verdictConfidence", "verdictEvidenceHash"
)


def case_report(task):
    evaluator = task.get("evaluator")
    is_internet_court = (
        task.get("chainId") in (8453, 4217) and (evaluator or "").lower() == INTERNET_COURT_ADDRESS
    )
    verdict = {key: task.get(key) for key in VERDICT_FIELDS}
    return {
        "source": f"{API}/{task['id']}",
        "task": {key: task.get(key) for key in ("id", "description", "status", "chainId")},
        "evaluator": evaluator,
        "internetCourt": is_internet_court,
        "verdict": verdict if verdict["verdictType"] is not None else None,
        "settlementTransactions": [
            award["settlementTxHash"]
            for award in task.get("awards", [])
            if award.get("settlementTxHash")
        ],
    }



def get_json(url):
    response = subprocess.run(
        ["curl", "--fail", "--silent", "--show-error", "--max-time", "15", url],
        check=True, capture_output=True, text=True,
    )
    return json.loads(response.stdout)


def settlement_report(task_id, index):
    matches = [
        case for case in index["evaluations"]
        if case["venue"] == "taskmarket" and case["id"].lower() == task_id.lower()
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one completed court record, found {len(matches)}")
    case = matches[0]
    transfers_by_role = {}
    for transfer in case["settlement"]["transfers"]:
        role = transfer["role"]
        transfers_by_role[role] = transfers_by_role.get(role, 0) + int(transfer["units"])
    return {
        "source": COURT_INDEX,
        "caseId": case["id"],
        "paymentNetwork": case["network"],
        "rulingNetwork": case["rulingNetwork"],
        "brief": case["brief"],
        "verdict": case["verdict"],
        "rulings": [
            {key: ruling.get(key) for key in ("milestone", "rubric", "result", "reason", "tx")}
            for ruling in case["rulings"]
        ],
        "marketDispute": case.get("nativeDispute"),
        "settlementTransaction": case["settlement"]["tx"],
        "settlementBaseUnitsByRole": transfers_by_role,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_id", help="Public Taskmarket task ID")
    parser.add_argument("--court", action="store_true", help="Read the official completed court index")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", args.task_id):
        parser.error("Invalid task ID")
    try:
        if args.court:
            report = settlement_report(args.task_id, get_json(COURT_INDEX))
        else:
            task = get_json(f"{API}/{args.task_id}")
            if not isinstance(task, dict) or not task.get("id"):
                raise ValueError("No public task record returned")
            report = case_report(task)
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except subprocess.CalledProcessError as error:
        print(error.stderr.strip(), file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Could not read public case: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
