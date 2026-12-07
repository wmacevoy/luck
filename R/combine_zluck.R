# Combine independent zluck values when each trial has the same df
# zl : numeric vector of zluck values (independent trials)
# df : scalar df for all trials, or a vector the same length as zl
# returns: list(zl = combined_zluck, df = total_df, r = combined_radius)
combine_zluck <- function(zl, df) {
  zl <- as.numeric(zl)
  n  <- length(zl)
  if (length(df) == 1L) df <- rep(df, n)
  stopifnot(length(df) == n, all(is.finite(zl)), all(df > 0), all(is.finite(df)))

  # Reconstruct each trial’s radius r_i = zl_i + sqrt(df_i - 1/2)
  # Guard against tiny negative roundoff
  r <- pmax(0, zl + sqrt(df - 0.5))

  r2_sum <- sum(r^2)
  df_tot <- sum(df)
  zl_tot <- sqrt(r2_sum) - sqrt(df_tot - 0.5)

  list(zl = zl_tot, df = df_tot, r = sqrt(r2_sum))
}
