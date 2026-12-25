%global debug_package %{nil}

# compile against kerberos
%bcond_with kerberos
# enable sasl2 (includes kerberos via sasl)
%define enable_sasl2 1

Name:           neomutt
Version:        20260616
Release:        1
Summary:        A command line mail reader based on Mutt
Group:          Networking/Mail
License:        GPL‑2.0‑only
URL:            https://www.neomutt.org/
Source0:        https://github.com/neomutt/neomutt/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  pkgconfig(lua)
BuildRequires:  pkgconfig(ncursesw)
BuildRequires:  pkgconfig(gnutls)
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  pkgconfig(libidn2)
BuildRequires:  pkgconfig(libpcre2-8)
BuildRequires:  pkgconfig(sqlite3)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(gpgme)
%if %enable_sasl2
BuildRequires:  pkgconfig(libsasl2)
%endif
%if %{with kerberos}
BuildRequires:	krb5-devel
%endif
BuildRequires:  xsltproc
BuildRequires:  docbook-dtds
BuildRequires:  docbook-style-xsl
BuildRequires:  db-devel >= 5.3
BuildRequires:  gettext
BuildRequires:  lynx
BuildRequires:  tcl
BuildRequires:  make

Requires:       urlscan
Requires:       sasl-plug-login
%if %{with kerberos}
Requires:	    sasl-plug-gssapi
%endif

%description
What is NeoMutt?

    NeoMutt is a project of projects.
    A place to gather all the patches against Mutt.
    A place for all the developers to gather.

Hopefully this will build the community and reduce duplicated effort.

NeoMutt was created when Richard Russon (FlatCap) took all the old Mutt
patches, sorted through them, fixed them up and documented them.

%package doc
Summary:        Documentation and examples for NeoMutt
Group:          Documentation
BuildArch:      noarch

%description doc
This package contains the documentation and examples for NeoMutt.

%prep
%autosetup -p1 -n %{name}-%{version}

%build
export CC=cc
# autosetup probes only tclsh, tclsh8.5-8.7; Cooker ships tclsh9.x
autosetup_tclsh=""
for _t in tclsh tclsh9.1 tclsh9.0 tclsh8.6; do
    if command -v "$_t" >/dev/null 2>&1; then
        autosetup_tclsh="$(command -v "$_t")"
        break
    fi
done
export autosetup_tclsh

conf_opts="--lua --gpgme --full-doc --gnutls"
conf_opts="$conf_opts --docdir=%{_docdir}/%{name}-doc"
conf_opts="$conf_opts --bdb --pgp --smime --locales-fix --idn2 --pcre2 --zstd --zlib"
conf_opts="$conf_opts --disable-idn --libdir=%{_libdir}"
conf_opts="$conf_opts --disable-maintainer-mode --disable-dependency-tracking"
conf_opts="$conf_opts --sqlite --with-lock"

%if %{with kerberos}
conf_opts="$conf_opts --gss"
%else
conf_opts="$conf_opts --disable-gss"
%endif

%if %enable_sasl2
conf_opts="$conf_opts --sasl"
%else
conf_opts="$conf_opts --disable-sasl"
%endif

./configure $conf_opts

# neomutt automatically adds /lib and /usr/lib regardless of arch, so this fixes it
sed -i "s|L/lib|L/%{_lib}|g" Makefile
sed -i "s|L/usr/lib|L/usr/%{_lib}|g" Makefile

%make_build

%install
%make_install

%find_lang %{name}

%files -f %{name}.lang
%config(noreplace) %{_sysconfdir}/%{name}rc
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_libexecdir}/%{name}/
%{_mandir}/man1/*.1*
%{_mandir}/man5/*.5*

%files doc
%{_docdir}/%{name}-doc/
