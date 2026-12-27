# Appendix: the exact number

*Luck* and *Wild Luck* use one signed number, the coin-luck
$C = \log_2 \frac{L}{1-L}$.  It is the heads less the tails.  Whenever one of
them is three or more, the other is a small fraction of a coin, so the ruler
and $C$ agree; they differ only near the middle, where both mean "nothing".
In a spreadsheet: `=LOG(L/(1-L),2)`.
