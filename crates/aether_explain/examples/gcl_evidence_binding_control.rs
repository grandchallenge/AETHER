// Same-language direct identity comparator, deliberately independent of AETHER.
use std::collections::{BTreeMap, BTreeSet};
use std::error::Error;
use std::io::{self, BufRead};

fn main() -> Result<(), Box<dyn Error>> {
    let mut scenarios = BTreeMap::<String, BTreeMap<(u64, u64), (String, u64)>>::new();
    for line in io::stdin().lock().lines() {
        let line = line?;
        let f: Vec<_> = line.split('\t').collect();
        assert_eq!(f.len(), 7);
        assert!(!f[5].is_empty() && f[6].len() == 64);
        let rows = scenarios.entry(f[0].into()).or_default();
        assert!(rows
            .insert((f[2].parse()?, f[3].parse()?), (f[4].into(), f[1].parse()?))
            .is_none());
    }
    let mut output = BTreeSet::new();
    for (case, rows) in scenarios {
        let read = |e, a| &rows[&(e, a)];
        let mut put = |e, k: &str, v: &str, mut ids: Vec<u64>| {
            ids.sort_unstable();
            let support = ids.iter().map(u64::to_string).collect::<Vec<_>>().join(",");
            assert!(output.insert(format!("{case}\t{e}\t{k}\t{v}\t{support}")));
        };
        let (head, hi) = read(4082, 1);
        let (state, si) = read(4082, 2);
        let (expected, ei) = read(4082, 3);
        let (observed, oi) = read(4082, 4);
        put(4082, "context_state", state, vec![*si]);
        let tag = if observed == "unknown" {
            "source_unknown"
        } else if expected == observed {
            "source_match"
        } else {
            "source_mismatch"
        };
        put(4082, tag, expected, vec![*ei, *oi]);
        for &(e, a) in rows.keys() {
            if a != 7 {
                continue;
            }
            let (link, li) = read(e, 7);
            assert_eq!(link, "4082");
            let (ch, ci) = read(e, 5);
            let (conclusion, ki) = read(e, 6);
            let tag = if head == "unknown" {
                "check_unknown"
            } else if head == ch {
                "check_bound"
            } else {
                "check_stale"
            };
            put(e, tag, conclusion, vec![*hi, *ci, *ki, *li]);
        }
    }
    for line in output {
        println!("{line}");
    }
    Ok(())
}
