# normalluck.R -- port of scilab/normalluck.sci (removed 2026-12-08; python/luck.py has normalluck)
# Framework normal-luck approximation (normal.tex eq. L_N = (1/2)(1 + erf(z_L))).
# Returns L (lower-tail "luck") and U (upper-tail "unluck").
#
# Uses the relation 0.5 * erfc(-zl) = pnorm(zl * sqrt(2)).
# `lower.tail = FALSE` and `log.p = TRUE` keep U accurate deep in the tail.
normalluck <- function(x, mu, Sigma) {
  z  <- zluck(x, mu, Sigma)
  zl <- z$zl
  q  <- zl * sqrt(2)
  L      <- pnorm( q)                                      # may saturate at 1
  U      <- pnorm( q, lower.tail = FALSE)                  # stable upper tail
  log_L  <- pnorm( q,                  log.p = TRUE)
  log_U  <- pnorm( q, lower.tail = FALSE, log.p = TRUE)
  list(L = as.numeric(L), U = as.numeric(U),
       log_L = as.numeric(log_L), log_U = as.numeric(log_U),
       zl = as.numeric(zl), df = z$df)
}
