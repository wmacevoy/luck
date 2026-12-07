# mnluck.R
# x: df x nsamps (columns = samples)
# returns: list(L, U) or, if log.p=TRUE, list(logL, logU)
mnluck <- function(x, mu, Sigma, log.p = FALSE) {
  z <- zluck(x, mu, Sigma)
  df <- z$df
  r2 <- (z$zl + sqrt(df - 1/2))^2  # = ||z||^2

  # Chi-square(df) CDFs computed stably in both tails
  if (!log.p) {
    L <- pchisq(r2, df = df, lower.tail = TRUE,  log.p = FALSE)  # stable near 0
    U <- pchisq(r2, df = df, lower.tail = FALSE, log.p = FALSE)  # stable when L ~ 1
    return(list(L = as.numeric(L), U = as.numeric(U)))
  } else {
    logL <- pchisq(r2, df = df, lower.tail = TRUE,  log.p = TRUE)
    logU <- pchisq(r2, df = df, lower.tail = FALSE, log.p = TRUE)
    return(list(logL = as.numeric(logL), logU = as.numeric(logU)))
  }
}
