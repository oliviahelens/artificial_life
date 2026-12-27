# Corrections to the locked page

27 December 2026. `docs/prereg.md` stays as it was locked. The code it describes was locked too and has not changed, so no result moves. These are places where the page described the code or the data wrongly, found by the referee pass on the paper.

| The page says | What is true |
|---|---|
| Takeover: bytes "copied twice or more in the **last** 32 epochs" | The code labels every byte and runs a copy of the soup for the **next** 32 epochs. Soups with under 1% copiers get this check only every 512 epochs, so takeovers by fragments are logged late: all 20 in `inv_stub` and `inv_conveyor` read exactly 512. Counting such takeovers as very early instead leaves H2's lead at +0.086 (0.053 to 0.132). |
| None of the held-out families had been seen (`langs/heldout.txt`: "no close relative among the 14 pilot languages") | `skew` has the same instructions and head start as BFF, a pilot language, and as the training family `density`. Only the proportions are new. Without `skew` H2's lead is +0.095 (0.055 to 0.144). |
| "H2 **above 28 bits** is checked only by its own repeatability" | That holds from about 23 bits. Above that, plain drawing never found more than 4 copiers. |
| "Languages were built to make H1 and H2 disagree" | Of the 45 invented ones, 16 were. 15 were aimed at splitting H2 from H3 and 14 were free. Without the 16, H2's lead is +0.061 (97.5%: 0.024 to 0.105). |

The figures come from `scripts/review.py`. They were not preregistered.
