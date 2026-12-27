# What does it take for a program to start copying itself?

*Draft for Substack, 27 December 2026. Figures come from the project's logs. Claude (Anthropic) wrote the code, ran the experiments and drafted this text under my direction.*

Fill a tank with 16,384 tiny programs of pure random junk. Pick two, join them end to end, run the result, pull them apart and put them back. Do that for everyone, thousands of times, with the odd random typo. Nothing rewards anything.

In some tanks, nothing ever happens. In others, after a while, almost every program is a copy of a copy of a copy. Something in there started replicating, and nobody asked it to.

A 2024 paper by Blaise Agüera y Arcas and colleagues made this famous. It also left a puzzle. The effect showed up in some programming languages and not in others. In one minimal language, SUBLEQ, they never saw it. They suggested a reason: the shortest self-copying program in SUBLEQ is long.

It's a sensible guess. We wanted to know how far it goes.

## Short is not the same as likely

Think of a password. Is a three-character password easier to guess than a ten-character one? Usually. But if the three characters come from an alphabet of thousands and the ten only from {0, 1}, the long one is easier.

Languages are like that. A self-copier may need only three instructions, but if just one byte in 256 stands for each, random junk will rarely contain it. Another may need eight, with so many bytes standing for each that junk spells it out all the time.

So there are two theories. **Length:** the shorter the shortest self-copier, the sooner it takes over. **Odds:** what counts is the chance that random junk happens to be a self-copier, of any length or shape.

## The bet

To tell them apart you need languages where they disagree, so we built 244 small ones, all variations on one simple machine. Some have common copy instructions, some rare ones. In some, the reading and writing positions start in awkward places. Forty-five were invented by AI agents, a third of them with the brief to set the two theories against each other.

For each language we worked out both numbers, the shortest self-copier and the odds, without running a tank. We used 125 languages to learn from. For the other 119, we wrote down our predictions and froze the analysis code before running any of them. Then we ran 1,190 tanks.

## The result

Take two tanks from different languages, and ask which was taken over first. A coin is right 50% of the time.

- **Length is right 75% of the time.**
- **Odds are right 84% of the time.**

Much of that comes from telling easy languages from hopeless ones. Among the in-between languages it's 63% for length and 71% for odds.

So the guess in the paper pointed the right way, but length is half the story. When two languages have similar odds, knowing which has the shorter self-copier is no better than a coin (52%).

The other half is simple. Take the shortest self-copier and account for how rare its instructions are, and you're right about 80 to 82% of the time. We couldn't show that our elaborate count of *every* possible self-copier does better than that. Length, plus how common the parts are: that's most of what we could predict.

## The part I didn't expect

Here is the picture I had in mind. Somewhere in the junk there happens to be a self-copier. It copies itself, the copies copy themselves, and that's the takeover.

That's often what happens when self-copiers are common. We traced 207 tanks back to the program that founded the winning family. In the easiest languages, the founder was a self-copier in 45 tanks out of 54.

In the languages where fewer than one random program in 260,000 is a self-copier, the founder never was: 0 out of 30. In 29 of those 30 tanks there was no self-copier anywhere in the original junk. The founder was junk. It met another piece of junk, and usually what came out of that meeting, or of one of the next few, could copy itself. The tank didn't *find* its first self-copier. It *made* it.

The clearest case is a language where the odds of junk being a self-copier came out at 1 in 2⁶⁹, which is to say never. Every tank was taken over within 120 rounds. There, a program that starts with a copy instruction smears that one byte over everything, itself included. It doesn't copy itself; it destroys itself and leaves behind something new. The something new is a perfect copier.

## Ladders

Two languages went further. They had no self-copiers at the start, as far as we could find, but many programs that could copy a *bit* of themselves: two bytes, or four. Those that copied a little more left a little more behind.

In one of them we watched the whole tank climb. At the start 2% could copy six bytes of themselves, after 32 rounds 40%, after 64 rounds all of them. By round 72 all ten tanks had been taken over. It looks a lot like evolution getting going *before* there is anything that can properly reproduce.

It's no law, though. A third language had even more of these partial copiers and showed no climb at all for 240 rounds. It was taken over in the end, much later.

## Failures to launch

In some languages self-copiers arrive right on time and then get nowhere, because each time one meets an ordinary neighbour it is damaged more often than it copies. In one tank they reached 90% of the population, and within 400 rounds a single one was left. Getting replication started and keeping it going are different problems.

## What this doesn't show

The odds don't settle everything. We re-ran 20 in-between languages in tanks eight times bigger. Takeovers came about seven times sooner, and the quick languages stayed quick. But in those 20 the odds were barely better than a coin at either size (57% and 55%). Something we haven't measured decides much of the order there.

These are toy languages, all built on one kind of machine, and none of them is like SUBLEQ. We built some of them to make the two theories disagree. Without those, the gap shrinks from 9 points to 6. Apart from those bigger tanks, there was one tank design and one mutation rate. Finding the shortest self-copier is a search, so we may have missed a shorter one somewhere.

Only the bet itself was fixed in advance. The founders, the ladders and the failures came from looking afterwards, in a few tanks per language and mostly in the quick ones. They are leads, not findings.

But I like the shape of the answer. Whether something starts copying itself depends on how short the recipe is, how common the ingredients are, and, when both are against you, on what junk makes when it runs into other junk.

*Everything is in the repository: code, languages, logs, and the predictions as they stood before the test.*
