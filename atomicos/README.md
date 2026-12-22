# atomicos

Packages the [atomicos](https://github.com/maciej-lech/atomicos) image needs patched, rebuilt or repackaged, built in
COPR [`maciej-lech/atomicos`](https://copr.fedorainfracloud.org/coprs/maciej-lech/atomicos/) (chroots
`fedora-45-x86_64` and `fedora-rawhide-x86_64`).

## Image integration

- The image installs each package with `copr_install_isolated "maciej-lech/atomicos" <name>`; patched Fedora packages
  also get `assert_from_repo "copr:copr.fedorainfracloud.org:maciej-lech:atomicos" <name>`, so a newer Fedora build
  fails the image build instead of silently dropping the patch
- Merge the package change here first and wait for the COPR build, then rebuild the image (Actions > Build container
  image in atomicos, or `gh workflow run build.yml -R maciej-lech/atomicos`)

## niri

Fedora dist-git `rpms/niri` f45 (commit in `%global fedora_commit`) plus one patch from the
`proto/pause-drm-on-exit-v26.04` branch: pause the DRM devices before exit, so outputs stay lit for the next
compositor at the greeter to session handoff (niri discussion [#4763](https://github.com/niri-wm/niri/discussions/4763)).
Regenerate the patch with `git format-patch --no-signature v26.04..<branch>` and drop the email from the `From:` line.
`rpkg.conf` fetches the tarballs in `sources` from Fedora's lookaside cache.

When Fedora's f45 branch moves, Renovate opens a PR (label `fedora-rebase`) bumping `fedora_commit`. On that branch,
copy Fedora's new files, re-add the local changes, set `Release:` to Fedora's release plus `.1.atomicos`, then merge.

## orca-ide

[Orca](https://github.com/stablyai/orca) release RPM repackaged (no source build). Upstream installs to `/opt`, which the
image replaces with a symlink to `/var`, so the bundle moves to `/usr/lib64/orca-ide`. The command is `orca-ide`;
`/usr/bin/orca` is the GNOME screen reader. The bundle's `package-type` marker says `deb`, so on Fedora the app counts as
externally managed and does not offer to install updates. Renovate bumps and merges it the same way as zeron.

## zeron

[Zeron](https://github.com/zeronsh/zeron) release tarballs repackaged as is (no source build), installed to
`/usr/lib64/zeron` with `/usr/bin/zeron`. Outside `~/.zeron/app` the app counts as unmanaged and does not update
itself, so updates come from the package: Renovate bumps `Version:` from the GitHub releases and merges the PR once the
mock build passes, and the merge rebuilds it in COPR. `%changelog` stays empty, since Renovate only touches `Version:`.
