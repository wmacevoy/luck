# The same pixi environment as a local build (pixi.toml), baked into an image.
# It activates the "test" environment, which is the build toolchain (tectonic,
# python, make) plus what the reference implementations' tests need (numpy,
# scipy, sympy, R, testthat). Build context is the repo root; .dockerignore
# limits it to pixi.toml and this directory.
ARG PIXI_VERSION=0.84.1
FROM ghcr.io/prefix-dev/pixi:${PIXI_VERSION}

WORKDIR /opt/luck
COPY pixi.toml .
# No lock file is committed, so the environment is solved at image build.
# The shell hook activates it (PATH, ENGINE=tectonic) for any command run in
# the container, whatever the working directory or user.
RUN pixi install -e test \
 && pixi shell-hook -e test -s bash > /opt/luck/activate.sh \
 && chmod -R a+rX /opt/luck \
 && printf '#!/bin/bash\nsource /opt/luck/activate.sh\nexec "$@"\n' > /usr/local/bin/luck-env \
 && chmod +x /usr/local/bin/luck-env

# Tectonic caches downloaded TeX packages here; mount it to keep them.
ENV XDG_CACHE_HOME=/cache
RUN mkdir -p /cache && chmod 1777 /cache

WORKDIR /workspace
ENTRYPOINT ["luck-env"]
CMD ["make", "all"]
