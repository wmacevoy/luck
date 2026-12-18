# climate_data.R -- GHCN-Daily station selection, download, parsing, annual TMAX.
#
# Public:
#   load_gsn_stations(file, stride)  -- pre-registered selection from station list
#   fetch_dly(id, cache_dir)         -- cached download of one station's .dly file
#   parse_dly(path)                  -- parse fixed-width .dly into element/year/month/values
#   annual_tmax(dly)                 -- annual mean TMAX with QC (12 months, >=20 days/month)

load_gsn_stations <- function(file = "data/ghcnd-stations.txt", stride = 10) {
  if (!file.exists(file)) {
    dir.create(dirname(file), showWarnings = FALSE, recursive = TRUE)
    url <- "https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt"
    download.file(url, file, mode = "wb", quiet = TRUE)
  }
  lines  <- readLines(file)
  is_gsn <- substr(lines, 73, 75) == "GSN"
  hits   <- which(is_gsn)
  picks  <- hits[seq(1, length(hits), by = stride)]
  ids    <- substr(lines[picks], 1, 11)
  names  <- trimws(substr(lines[picks], 42, 71))
  Map(function(i, n) list(name = n, id = i), ids, names)
}

fetch_dly <- function(id, cache_dir = "data") {
  dir.create(cache_dir, showWarnings = FALSE, recursive = TRUE)
  cache <- file.path(cache_dir, sprintf("%s.dly", id))
  if (!file.exists(cache)) {
    url <- sprintf("https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/%s.dly", id)
    tryCatch(download.file(url, cache, mode = "wb", quiet = TRUE),
             error = function(e) { unlink(cache); NULL })
  }
  if (file.exists(cache) && file.size(cache) > 0) cache else NULL
}

parse_dly <- function(path) {
  lines <- readLines(path)
  if (length(lines) == 0) return(NULL)
  year    <- as.integer(substr(lines, 12, 15))
  month   <- as.integer(substr(lines, 16, 17))
  element <- substr(lines, 18, 21)
  vals <- matrix(NA_real_, nrow = length(lines), ncol = 31)
  for (d in 1:31) {
    s <- 22 + (d - 1) * 8
    v <- as.integer(substr(lines, s, s + 4))
    v[v == -9999] <- NA
    v[substr(lines, s + 6, s + 6) != " "] <- NA   # QFLAG: failed a NOAA quality check
    vals[, d] <- v / 10
  }
  list(year = year, month = month, element = element, vals = vals)
}

annual_tmax <- function(dly) {
  keep <- dly$element == "TMAX"
  if (!any(keep)) return(NULL)
  yr <- dly$year[keep]; mo <- dly$month[keep]; v <- dly$vals[keep, , drop = FALSE]
  mm <- rowMeans(v, na.rm = TRUE); nn <- rowSums(!is.na(v))
  mm[nn < 20] <- NA
  years <- sort(unique(yr))
  ann <- sapply(years, function(y) {
    rows <- which(yr == y)
    if (length(rows) < 12) return(NA_real_)
    mns <- tapply(mm[rows], mo[rows], mean)
    if (length(mns) < 12 || any(is.na(mns))) return(NA_real_)
    mean(mns)
  })
  data.frame(year = years, t = ann)[!is.na(ann), ]
}
