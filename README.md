# After a release: what does the application say that it never said before?

The day after a release, the log has thousands of lines nobody has seen, because every number, address and identifier
changes. This script removes what changes and lists only the **messages the old version never wrote**, with a count
and one example each.

```
python logcheck.py before.log after.log
```

Python standard library only.

## Test on real logs

16 systems, 2,000 lines each, with the kind of every message labelled by the
[Loghub](https://github.com/logpai/loghub) authors (Zhu et al., ISSRE 2023). For each run, a file is cut in two and three
kinds of messages are taken out of the first half, as if a release had added them. 8 systems were used to choose the only
setting (0.8). The other 8 were used once, for this table:

| 8 systems never used for the setting, 20 runs each | |
|---|---|
| New kinds of messages named | 3,983 of 4,500 (88.5 %) |
| Names on the list that were not new | 240 of 4,175 (5.7 %) |
| Lines never seen as such, per run | 538 |
| Messages to read, per run | 26 |

Mac is the hardest (76 messages to read per run) and Thunderbird gives most of the wrong names (189 of 240).

## Limits

- **11.5 % of the new messages are missed**, because they look like an old one. "Connection to server opened by user" and
  "Connection to server refused by user" can be taken for the same message. The setting is a choice between missing some
  and reading more.
- The logs are real, the releases are not: I took messages out of the first half.
- A message that existed before and is now written ten times more often is not reported.
- One message per line: a long Java error over 40 lines must be put on one line first.

Data is not copied here: `sh get_data.sh`, then `python trial.py` (`python trial.py tune` for the setting).
Tests: `python -m pytest`.
