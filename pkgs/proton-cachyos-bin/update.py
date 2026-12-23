#!/usr/bin/env python3
# ruff: noqa:E402
# ------------------------------------------------------------------------------
# Adds new proton-ge-custom versions to the manifests in proton-ge-custom-bin.
# This should be run through `nix develop` to ensure the correct tools are
# available.
# ------------------------------------------------------------------------------
import sys, os  # noqa:E401
from functools import reduce

compose = lambda fs: lambda v: reduce(lambda a, f: f(a), fs, v)  # noqa:E731
here = os.path.dirname(os.path.realpath(__file__))
project_root = (compose([os.path.dirname] * 2))(here)
sys.path.append(os.path.join(project_root, "lib", "python"))
# ------------------------------------------------------------------------------
from typing import override
from os.path import join
from nix_proton.updater import GitHubReleaseUpdater
from nix_proton import manifests
from nix_proton import feedback
from nix_proton import github

PDIR = os.environ.get("UPDATE_PACKAGE_DIR", here)


class Updater(GitHubReleaseUpdater):
    repo = github.get_repo("CachyOS", "proton-cachyos")
    manifest = manifests.load(join(PDIR, "manifest.toml"))
    manifest_x86_64_v3 = manifests.load(join(PDIR, "manifest-x86-64-v3.toml"))
    manifest_x86_64_llvm = manifests.load(join(PDIR, "manifest-x86-64-llvm.toml"))
    manifest_x86_64_v3_llvm = manifests.load(join(PDIR, "manifest-x86-64-v3-llvm.toml"))

    assert_num_assets_added = 5

    @override
    def get_version_name(self) -> str:
        v = self.release.tag
        v = v.removeprefix("cachyos-")
        v = v.removesuffix("-slr")
        return v

    @override
    def process_asset(self):
        file = self.asset.name

        # x86_64-linux
        if file.endswith("-slr-x86_64.tar.xz"):
            self.add_download_to_manifest(
                system="x86_64-linux",
                manifest=self.manifest,
            )
            return

        # x86_64-linux (x86-64-v3)
        if file.endswith("-slr-x86_64_v3.tar.xz"):
            self.add_download_to_manifest(
                system="x86_64-linux",
                manifest=self.manifest_x86_64_v3,
            )
            return

        # x86_64-linux (LLVM)
        if file.endswith("-slr-x86_64-llvm.tar.xz"):
            self.add_download_to_manifest(
                system="x86_64-linux",
                manifest=self.manifest_x86_64_llvm,
            )
            return

        # x86_64-linux (x86-64-v3, LLVM)
        if file.endswith("-slr-x86_64_v3-llvm.tar.xz"):
            self.add_download_to_manifest(
                system="x86_64-linux",
                manifest=self.manifest_x86_64_v3_llvm,
            )
            return

        # aarch64-linux
        if file.endswith("-slr-arm64.tar.xz"):
            self.add_download_to_manifest(
                system="aarch64-linux",
                manifest=self.manifest,
            )
            return

        # unknown arch
        if file.endswith(".tar.xz"):
            feedback.unknown_asset(file)
            raise Exception(f"New proton-cachyos package: {file}")


if __name__ == "__main__":
    updater = Updater()
    updater.run()
