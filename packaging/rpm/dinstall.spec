Name:           dinstall
Version:        2.1.2
Release:        1%{?dist}
Summary:        Lightweight cross-distribution package installer
License:        LicenseRef-DSAL-MOD-1.0
URL:            https://github.com/DevLabStudy/dinstall-cli
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  desktop-file-utils
Requires:       python3 >= 3.9
Requires:       python3-gobject
Requires:       gtk3
Requires:       polkit
Requires:       /usr/bin/pkexec
Requires:       /usr/bin/dnf

%description
dinstall provides a GTK desktop interface and terminal tools for searching,
installing and removing software through native Linux package managers.

%prep
%autosetup -n %{name}-%{version}

%build

%install
mkdir -p %{buildroot}%{_prefix}/lib/dinstall
install -Dm755 dinstall.py %{buildroot}%{_prefix}/lib/dinstall/dinstall.py
install -Dm644 detect.py package_manager.py bundles.json catalog.json gui.py \
    %{buildroot}%{_prefix}/lib/dinstall/
install -Dm644 setup_wizard.py system_integration.py updater.py \
    %{buildroot}%{_prefix}/lib/dinstall/
touch %{buildroot}%{_prefix}/lib/dinstall/.rpm-managed
install -Dm755 packaging/dinstall-wrapper %{buildroot}%{_bindir}/dinstall
install -Dm644 packaging/dinstall.desktop \
    %{buildroot}%{_datadir}/applications/dinstall.desktop
desktop-file-validate %{buildroot}%{_datadir}/applications/dinstall.desktop
install -Dm644 packaging/dinstall.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/dinstall.svg

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/dinstall
%{_prefix}/lib/dinstall/
%{_datadir}/applications/dinstall.desktop
%{_datadir}/icons/hicolor/scalable/apps/dinstall.svg

%changelog
* Mon Dec 21 2026 DevLabStudy <devlabstudy@devlabstudy.ovh> - 2.1.2-1
- Package RPM dependencies and integrate with DNF-managed installation.

* Sun Dec 13 2026 DevLabStudy <devlabstudy@devlabstudy.ovh> - 2.1.1-1
- Initial RPM packaging for Fedora and compatible distributions.
