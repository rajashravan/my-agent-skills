---
name: coin-flip
description: Flip a coin using a random number generator. Use when asked to flip a coin, toss a coin, call heads or tails, or settle something with a random binary choice.
---

To flip a coin, use the command that picks one of two outcomes at random:

```bash
[ $((RANDOM % 2)) -eq 0 ] && echo Heads || echo Tails
```

```powershell
Get-Random -InputObject Heads, Tails
```

For several flips, run the command once per flip and report each result.

If the user assigned meanings to the sides ("heads we ship, tails we wait"),
report the outcome in those terms.
