# Upstream release RPM, repackaged; nothing to build from source
%global debug_package %{nil}
%global _build_id_links none
# Keep the bundle byte for byte: no strip, no shebang mangling
%global __os_install_post %{nil}
# Bundled libraries, some for other architectures and musl (remote hosts)
%global __provides_exclude_from ^%{_libdir}/%{name}/.*$
%global __requires_exclude_from ^%{_libdir}/%{name}/resources/.*$
%global __requires_exclude ^libffmpeg\\.so.*$

Name:           orca-ide
# renovate: datasource=github-releases depName=stablyai/orca extractVersion=^v(?<version>.+)$
Version:        1.4.319
Release:        1%{?dist}
Summary:        Next-gen IDE for parallel agentic development

License:        MIT
URL:            https://github.com/stablyai/orca
Source0:        %{url}/releases/download/v%{version}/orca-ide-%{version}.x86_64.rpm
Source1:        https://raw.githubusercontent.com/stablyai/orca/v%{version}/LICENSE

ExclusiveArch:  x86_64

BuildRequires:  cpio
BuildRequires:  desktop-file-utils

# From the upstream RPM: loaded with dlopen or run as commands
Requires:       /usr/bin/dbus-send
Requires:       at-spi2-core
Requires:       libnotify
Requires:       libsecret
Requires:       libXScrnSaver
Requires:       libXtst
Requires:       python3
Requires:       python3-gobject
Requires:       xdg-utils
# Computer use on X11 and headless "orca-ide serve"
Recommends:     xclip
Recommends:     xdotool
Recommends:     xorg-x11-server-Xvfb

%description
Orca runs a fleet of coding agents (Claude Code, Codex, Cursor and others) in
parallel worktrees. The command is orca-ide, as /usr/bin/orca is the GNOME
screen reader. Installed outside /opt, which is not part of a bootc image;
updates come with the package.

%prep
%setup -q -c -T
rpm2cpio %{SOURCE0} | cpio -idm --quiet
cp -p %{SOURCE1} LICENSE
cp -p opt/Orca/LICENSE.electron.txt opt/Orca/LICENSES.chromium.html .

# On Fedora the app takes a deb marker for a repackaged build and does not offer to install updates;
# with rpm it would tell the user to install the upstream RPM
grep -qx rpm opt/Orca/resources/package-type
printf deb > opt/Orca/resources/package-type

%build

%install
install -d %{buildroot}%{_libdir} %{buildroot}%{_bindir} %{buildroot}%{_datadir}
cp -a opt/Orca %{buildroot}%{_libdir}/%{name}
# setuid as in the upstream %%post
chmod 4755 %{buildroot}%{_libdir}/%{name}/chrome-sandbox
cp -a usr/share/icons %{buildroot}%{_datadir}/
ln -s ../%{_lib}/%{name}/resources/bin/orca-ide %{buildroot}%{_bindir}/orca-ide

desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
    --set-key=Exec --set-value="%{_libdir}/%{name}/orca-ide %%U" usr/share/applications/orca-ide.desktop

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/orca-ide.desktop

%files
%license LICENSE LICENSE.electron.txt LICENSES.chromium.html
%{_bindir}/orca-ide
%{_libdir}/%{name}/
%{_datadir}/applications/orca-ide.desktop
%{_datadir}/icons/hicolor/*/apps/orca-ide.png

%changelog
