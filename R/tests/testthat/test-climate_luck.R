# tests/testthat/test-climate_luck.R
# The records luck and the exact combiner behind wild/climate.tex.
library(testthat)
local_edition(3)

source(testthat::test_path("..", "..", "climate_data.R"))
source(testthat::test_path("..", "..", "climate_luck.R"))

test_that("record_vector marks each new running maximum", {
  expect_equal(record_vector(c(3, 1, 4, 1, 5, 9, 2, 6)), c(1L, 0L, 1L, 0L, 1L, 1L, 0L, 0L))
})

test_that("records luck reads late records as lucky and no records as unlucky", {
  rising <- records_luck(1:40, nsim = 2e4, seed = 1)     # a record every year
  flat   <- records_luck(40:1, nsim = 2e4, seed = 1)     # only the first year
  expect_gt(rising$luck, 0.999)
  expect_lt(flat$luck, 0.5)
  expect_equal(rising$luck + rising$unluck, 1)
})

# wild/climate.tex, "Checking the pipeline": a test on random data cannot catch a
# combiner that reads unlucky stations as lucky, so check one known-unlucky input.
test_that("sixty stations at L = 0.01 combine to far too typical", {
  r <- luck_to_radius(rep(0.01, 60), rep(0.99, 60))
  expect_equal(combine_radii(r, rep(1, 60))$C, -339.6, tolerance = 1e-3)
})

test_that("an unlucky station pulls a lucky one back, and never adds to it", {
  lucky <- luck_to_radius(0.999, 0.001)
  both  <- combine_radii(c(lucky, luck_to_radius(0.01, 0.99)), c(1, 1))
  expect_lt(both$C, combine_radii(lucky, 1)$C)
})

# GHCN-Daily gives each day VALUE (5 characters) then MFLAG, QFLAG, SFLAG; a
# non-blank QFLAG means the value failed one of NOAA's quality checks.
test_that("parse_dly drops a value that failed a quality check", {
  day <- function(value, qflag = " ") sprintf("%5d %s ", value, qflag)
  days <- c(day(100), day(250, "I"), day(120), rep(day(-9999), 28))
  path <- tempfile(fileext = ".dly")
  on.exit(unlink(path))
  writeLines(paste0("XX000000001", "2000", "01", "TMAX", paste(days, collapse = "")), path)
  dly <- parse_dly(path)
  expect_equal(dly$vals[1, 1:3], c(10, NA, 12))
  expect_true(all(is.na(dly$vals[1, 4:31])))
})

# wild/climate.tex, "One station".  The station file is downloaded data and is not
# tracked, so this runs only where R/Verkhoyansk.R has already fetched it.
test_that("Verkhoyansk has seven records in 76 complete years", {
  path <- testthat::test_path("..", "..", "data", "RSM00024266.dly")
  skip_if_not(file.exists(path), "station file not downloaded")
  ann <- annual_tmax(parse_dly(path))
  ann <- ann[ann$year <= 2018, ]          # the years the chapter reads
  r <- records_luck(ann$t, nsim = 1e5, seed = 1)
  expect_equal(nrow(ann), 76)
  expect_equal(ann$year[r$m_obs == 1], c(1929, 1930, 1935, 1937, 1975, 1988, 2018))
  expect_equal(log2(r$luck / r$unluck), 2.78, tolerance = 0.05)
})
