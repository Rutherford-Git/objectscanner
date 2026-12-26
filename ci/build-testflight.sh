#!/usr/bin/env bash
set -euo pipefail
mkdir -p build
xcodebuild -version
asc version
build_number="${GITHUB_RUN_NUMBER:?}.${GITHUB_RUN_ATTEMPT:?}"
asc xcode archive \
  --project ObjectScanner.xcodeproj \
  --scheme ObjectScanner \
  --configuration Release \
  --destination 'generic/platform=iOS' \
  --archive-path build/ObjectScanner.xcarchive \
  --derived-data-path "$RUNNER_TEMP/objectscanner-derived" \
  --source-provenance \
  --xcodebuild-flag="CURRENT_PROJECT_VERSION=$build_number" \
  --xcodebuild-flag=DEVELOPMENT_TEAM=69X3GGKZBQ \
  --xcodebuild-flag=CODE_SIGN_STYLE=Manual \
  --xcodebuild-flag='CODE_SIGN_IDENTITY=Apple Distribution' \
  --xcodebuild-flag='PROVISIONING_PROFILE_SPECIFIER=ObjectScanner App Store' \
  --output json > build/archive-result.json
asc xcode export \
  --archive-path build/ObjectScanner.xcarchive \
  --ipa-path build/ObjectScanner.ipa \
  --signing-style manual \
  --team-id 69X3GGKZBQ \
  --output json > build/export-result.json
python3 ci/verify-ipa.py
