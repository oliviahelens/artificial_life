# What does it take for a program to start copying itself?

*Draft for Substack, 27 December 2026. Figures come from the project's logs. Claude (Anthropic) wrote the code, ran the experiments and drafted this text under my direction.*

Fill a tank with 16,384 tiny programs of pure random junk. Pick two, join them end to end, run the result, pull them apart and put them back. Do that for everyone, thousands of times, with the odd random typo. Nothing rewards anything.

In some tanks, nothing ever happens. In others, after a while, almost every program is a copy of a copy of a copy. Something in there learned to replicate, and nobody asked it to.

A 2024 paper by Blaise Agüera y Arcas and colleagues made this famous. It also left a puzzle. The effect showed up in some programming languages and not in others. In one minimal language, SUBLEQ, they never saw it. They suggested a reason: the shortest self-copying program in SUBLEQ is long.

It's a sensible guess. We wanted to know if it was the right one.

## Short is not the same as likely

Think of a password. Is a three-character password easier to guess than a ten-character one? Usually. But if the three characters come from an alphabet of thousands and the ten only from {0, 1}, the long one is easier.

Languages are like that. A self-copier may need only three instructions, but if just one byte in 256 stands for each, random junk will rarely contain it. Another may need eight, with so many bytes standing for each that junk spells it out all the time.

So there are two theories. **Length:** the shorter the shortest self-copier, the sooner it takes over. **Odds:** what counts is the chance that random junk happens to be a self-copier, of any length or shape.

## The bet

To tell them apart you need languages where they disagree, so we built 244 small ones. Some have common copy instructions, some rare ones. In some, the reading and writing positions start in awkward places. Forty-five were invented by AI agents told to come up with designs that would set the theories against each other.

For each language we worked out both numbers, the shortest self-copier and the odds, without running a tank. We used 125 languages to learn from. For the other 119, we wrote down our predictions and froze the analysis code before running any of them. Then we ran 1,190 tanks.

## The result

Take two tanks from different languages, and ask which was taken over first. A coin is right 50% of the time.

- **Length is right 75% of the time.**
- **Odds are right 84% of the time.**

So the guess in the paper pointed the right way, but length is mostly standing in for odds. The giveaway: when two languages have nearly the same odds, knowing which has the shorter self-copier is no better than a coin (52%).

There is a simpler version. Multiply the length of the shortest self-copier by how rare its instructions are, and you're right 80% of the time. If you want a language where life starts by itself, don't just make the recipe short. Make the ingredients common.

## The good part: where we were wrong

Odds got some languages badly wrong. We looked inside the 20 worst.

**Dominoes.** In one language, the odds of junk being a self-copier came out at 1 in 2⁶⁹, which is to say never. Every tank was taken over within 120 rounds. There, a program that starts with a copy instruction smears that one byte over everything, itself included. It doesn't copy itself; it destroys itself and leaves behind something new. But the something new is a perfect copier. We had been asking whether the *parent* could copy itself. We should have asked about the *child*.

**Ladders.** Two other languages had no self-copiers at the start, and the odds said there wouldn't be any. But they had many programs that could copy a *bit* of themselves: two bytes, or four. Those that copied a little more left a little more behind. We watched the whole tank climb: at the start 2% could copy six bytes of themselves, after 32 rounds 40%, after 64 rounds all of them. By round 72 every tank had been taken over. Nothing in our score could see that coming. It looks a lot like evolution getting going *before* there is anything that can properly reproduce.

It's rare, though. Only two of the 20 worked that way, and a third language with even more partial copiers sat still for hundreds of rounds.

**Failures to launch.** In some languages self-copiers arrive right on time and then get nowhere, because each time one meets an ordinary neighbour it is damaged more often than it copies. In one tank they reached 90% of the population, and within 400 rounds a single one was left. Getting life started and keeping it going are different problems.

## What this doesn't show

These are toy languages, and we built them to make the two theories disagree. The size of the gap, 84 against 75, describes this collection, not programming languages in general. One tank design, one mutation rate. Finding the shortest self-copier is a search, so we may have missed a shorter one somewhere. And the stories about the 20 misses came after the fact. They are leads, not findings.

But I like the shape of the answer. Whether something starts copying itself has less to do with how simple the simplest copier is than with how many ways there are to be one, and whether what comes just before a copier already helps itself along.

*Everything is in the repository: code, languages, logs, and the predictions as they stood before the test.*
