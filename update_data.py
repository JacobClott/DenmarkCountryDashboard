"""Fetch every metric from its primary source and save a snapshot under data/.

Run daily by .github/workflows/update-data.yml. A metric that fails keeps its previous snapshot.
Exit code 1 if any metric failed (so GitHub emails you), after saving all that succeeded.
"""
import sys

import dk_sources as S


def main() -> int:
    failed = []
    for m in S.METRICS:
        try:
            series = m["loader"]()
            S.save_snapshot(m["key"], series)
            last = series.df.dropna(subset=["value"]).iloc[-1]
            print(f"OK    {m['key']:6s} latest {last['value']:.4f} on {last['date']:%Y-%m-%d} ({series.source})")
        except Exception as e:  # noqa: BLE001
            failed.append(m["key"])
            print(f"FAIL  {m['key']:6s} {str(e)[:500]}")
    print(f"{len(S.METRICS) - len(failed)} of {len(S.METRICS)} updated" + (f"; kept old data for {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
