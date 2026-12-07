#!/usr/bin/env bash
set -euo pipefail

# Match the locally validated Terraform release. Verify the archive against the
# publisher's release checksum manifest before placing the binary on PATH.
version="1.17.0"
platform="linux_amd64"
base="https://releases.hashicorp.com/terraform/${version}"
tmp="$(mktemp -d /tmp/terraform-install.XXXXXX)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$HOME/.local/bin"
curl --fail --silent --show-error --location "$base/terraform_${version}_${platform}.zip" -o "$tmp/terraform.zip"
curl --fail --silent --show-error --location "$base/terraform_${version}_SHA256SUMS" -o "$tmp/SHA256SUMS"
(cd "$tmp" && grep "terraform_${version}_${platform}.zip$" SHA256SUMS | sha256sum --check --status)
unzip -q "$tmp/terraform.zip" -d "$tmp/bin"
install -m 0755 "$tmp/bin/terraform" "$HOME/.local/bin/terraform"
export PATH="$HOME/.local/bin:$PATH"
terraform version | grep -F "Terraform v${version}"
