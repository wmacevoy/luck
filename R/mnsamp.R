mnsamp <- function(nsamps, mu, Sigma) {
  mu <- as.numeric(mu)
  df <- length(mu)
  Z  <- matrix(rnorm(df * nsamps), nrow = df, ncol = nsamps)  # standard normals (cols = samples)
  U  <- chol(Sigma)  # Sigma = t(U) %*% U  (U is upper triangular)
  X  <- t(U) %*% Z   # gives covariance Sigma
  X  <- X + matrix(mu, nrow = df, ncol = nsamps)  # add mean to each column
  X
}
