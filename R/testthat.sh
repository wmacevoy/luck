#!/usr/bin/env bash
source "$(dirname -- "${BASH_SOURCE[0]}")"/context.sh
if ! R_exe -e 'testthat::test_dir("tests/testthat", stop_on_failure=TRUE, stop_on_warning=TRUE)'
then
  echo "ERROR: test-that $@ failed" 1>&2
  exit 1
fi
