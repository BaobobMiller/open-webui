# BaoJack Software — Framework and Dependency Licensing Report

Entry ID: development.framework.avalonia.licensing  
Revision: 1.0 — 2026-12-13  
Contributors: Baobob Miller & ChatGPT  
Controlled development baseline: Avalonia 11.3.23

## 1. Purpose and principal findings

 Avalonia provides a cross-platform graphical interface foundation for BaoJack software. Its MIT-licensed core permits commercial development, redistribution, proprietary application source, modification and independent forking without mandatory framework fees, royalties or subscriptions. These permissions do not automatically extend to optional components.

| <u>Requirement</u> | <u>Core framework finding</u> |
|---|---|
| Framework licensing fee | $0 |
| Runtime royalties | $0 |
| Mandatory subscription | None |
| Commercial distribution | Permitted |
| Proprietary BaoJack source | Permitted |
| Modification and forking | Permitted |

## 2. Dependency inventory

 A dependency is a component required by another component to build or operate. A transitive dependency is introduced indirectly. The following published package baseline identifies principal licenses and minimum versions; it does not substitute for a resolved package lock or a binary inventory.

### 2.1 Avalonia framework components

| <u>Package</u> | <u>Version</u> | <u>License</u> |
|---|---|---|
| Avalonia | 11.3.23 | MIT |
| Avalonia.Desktop | 11.3.23 | MIT |
| Avalonia.Themes.Fluent | 11.3.23 | MIT |
| Avalonia.Native | 11.3.23 | MIT |
| Avalonia.Win32 | 11.3.23 | MIT |
| Avalonia.X11 | 11.3.23 | MIT |
| Avalonia.FreeDesktop | 11.3.23 | MIT |
| Avalonia.Skia | 11.3.23 | MIT |
| Avalonia.Remote.Protocol | 11.3.23 minimum | MIT |
| Avalonia.BuildServices | 11.3.2 minimum | MIT |

 Avalonia.Win32 is the internal Windows platform adapter, not a separately developed Win32 GUI. The interface remains cross-platform Avalonia XAML and C#.

### 2.2 External managed dependencies

| <u>Package</u> | <u>Minimum version</u> | <u>License</u> | <u>Function</u> |
|---|---|---|---|
| MicroCom.Runtime | 0.11.0 | MIT | Native interoperability |
| SkiaSharp | 2.88.9 | MIT | Graphics rendering |
| HarfBuzzSharp | 8.3.1.1 | MIT | Text shaping |
| Tmds.DBus.Protocol | 0.21.3 | MIT | Linux desktop communication |
| System.IO.Pipelines | 8.0.0 | MIT | Supporting .NET functionality |

### 2.3 Native rendering dependencies

| <u>Package or engine</u> | <u>Minimum package version</u> | <u>Principal license</u> |
|---|---|---|
| SkiaSharp.NativeAssets.Win32 | 2.88.9 | MIT / native notices |
| SkiaSharp.NativeAssets.macOS | 2.88.9 | MIT / native notices |
| SkiaSharp.NativeAssets.Linux | 2.88.9 | MIT / native notices |
| SkiaSharp.NativeAssets.WebAssembly | 2.88.9 | MIT / native notices |
| HarfBuzzSharp.NativeAssets.Win32 | 8.3.1.1 | MIT / native notices |
| HarfBuzzSharp.NativeAssets.macOS | 8.3.1.1 | MIT / native notices |
| HarfBuzzSharp.NativeAssets.Linux | 8.3.1.1 | MIT / native notices |
| HarfBuzzSharp.NativeAssets.WebAssembly | 8.3.1.1 | MIT / native notices |
| Avalonia.Angle.Windows.Natives | 2.1.25547.20250602 | BSD-style / native notices |
| Google Skia | Embedded | BSD-3-Clause |
| HarfBuzz | Embedded | Old MIT |

 None of the principal licenses identified here requires a royalty or subscription. Native binaries may incorporate further statically linked libraries; their actual contents and notices must be verified before release. The platform-specific assets listed above are not necessarily all shipped together.

### 2.4 Dependency hierarchy

![Avalonia dependency hierarchy](dependencyHierarchy.svg)

 The illustration groups dependencies by function; it is not a literal NuGet restore graph. The package lock supplies the exact resolved graph.

## 3. Commercial products and independent alternatives

 BaoJack software must not depend upon non-permissively licensed Avalonia components, including free editions that require commercial license agreements or continuing vendor authorization.

| <u>Component</u> | <u>Disposition</u> |
|---|---|
| Avalonia core, Fluent theme, standard built-in controls | Permitted |
| Avalonia Accelerate, including Community Edition | Excluded |
| Avalonia XPF | Excluded |
| Commercial Visual Studio extension | Excluded |
| Commercial TreeDataGrid | Excluded |
| Accelerate WebView | Excluded |
| Accelerate Media Player | Excluded |
| Accelerate Markdown Renderer | Excluded |
| Legacy MIT-licensed extensions | Individually version-verified |

 When an excluded component supplies required functionality, an appropriate permissively licensed alternative must first be sought. Where no suitable alternative meeting BaoJack licensing and functional requirements can be located, BaoJack must design, write, implement, test and maintain its own replacement. Proprietary implementation code must not be copied or licensing controls circumvented. A legitimately available permissively licensed historical implementation may be maintained or forked after verification of its license.

## 4. Build telemetry

 Avalonia.BuildServices implements build-time telemetry. The following environment variable **must therefore be part of the standard BaoJack Avalonia build environment**:

```bat
set "AVALONIA_TELEMETRY_OPTOUT=1"
```

 This sets the documented telemetry opt-out for the current command environment and its child processes. Hosted and local builds must establish the equivalent environment setting before invoking the build. The setting is an officially supported option, not a means of circumventing licensing controls.

## 5. Native third-party licenses

 Native graphics and text libraries incorporate third-party material. Retaining only the Avalonia and SkiaSharp MIT texts is insufficient.

| <u>Library family</u> | <u>Permissive licensing route</u> |
|---|---|
| FreeType | FreeType License |
| Expat | MIT |
| zlib | zlib |
| libpng | libpng license |
| libjpeg-turbo | IJG / BSD / zlib |
| libwebp | BSD-style |
| ICU | Unicode / ICU |
| HarfBuzz | Old MIT |

 The FreeType License is an alternative to GPL licensing for FreeType; its attribution terms must be followed. These are identified dependency families, not a certified inventory of every embedded object.

 The [original license appendix](licenseAppendix.md) contains complete recovered upstream texts and native notices, including SkiaSharp's version-specific external dependency information. Read the license itself when reviewing a component. Additional references: [SkiaSharp component governance manifest](https://github.com/mono/SkiaSharp/blob/v2.88.9/cgmanifest.json), [ANGLE license](https://github.com/AvaloniaUI/angle/blob/avalonia-fork-master/LICENSE).

## 6. Microsoft .NET

| <u>Component</u> | <u>License</u> |
|---|---|
| .NET source | MIT |
| .NET library packages | Generally MIT |
| Linux and macOS .NET distributions | MIT, with third-party notices |
| Microsoft Windows .NET distribution | Microsoft .NET Library License |
| Compiled applications | Licenses of constituent components |

 Microsoft does not impose compiler-generated application royalties. Its Windows binary runtime has separate terms that require review before bundling. Framework-dependent deployment avoids redistribution of that runtime by BaoJack, but requires an installed runtime and must not silently replace the established portability requirement. An independently built MIT runtime may be investigated if necessary. No deployment exception is granted by this report.

## 7. Licensing and documentation requirements

 The following conservative license selection applies to Avalonia dependency evaluation; broader application of the proposed allowlist remains subject to Project Director approval.

| <u>License</u> | <u>Disposition</u> |
|---|---|
| MIT, Old MIT / X11, BSD-2-Clause, BSD-3-Clause, ISC, zlib | Permitted |
| Apache-2.0, FreeType, Unicode / ICU | Permitted with applicable notices and obligations |
| GPL, LGPL, AGPL | Excluded under the conservative policy; not inherently royalty-bearing |
| Proprietary community or commercial framework licenses | Excluded |
| Unknown or unspecified | Blocked pending verification |

 Every BaoJack project using Avalonia must include the complete original texts of all applicable licenses and notices in its standard documentation and applicable distributable packages. The operations manual must also contain these texts for human reading and review. License names, summaries and external links alone do not satisfy this requirement. The original text must remain unchanged; explanatory material must remain separate.

```text
licenses/
    Avalonia/
    SkiaSharp/
    HarfBuzzSharp/
    ANGLE/
    MicroCom/
    Tmds.DBus/
    DotNet/
THIRD-PARTY-NOTICES.txt
packages.lock.json
Directory.Packages.props
```

 Dependency versions must be explicitly controlled. Upgrading a package does not automatically approve new licensing terms. Builds must use locked restoration and reject unapproved dependencies; retain package hashes, original copyright notices and license texts. These validation mechanisms are requirements, not claims of completed implementation.

## 8. Audit disposition

| <u>Requirement</u> | <u>Finding</u> |
|---|---|
| Commercial development, distribution and proprietary source | Permitted by examined core licenses |
| Mandatory Avalonia royalties, subscriptions or commercial components | None identified |
| Independent maintenance and framework source | Permitted / available |
| Telemetry opt-out | Confirmed |
| Published dependency investigation | Examined baseline |
| Exact native binary inventory | Pending build-artifact verification |
| Windows self-contained runtime | Separate terms identified |

 Avalonia 11.3.23 is suitable as the initial controlled BaoJack GUI development baseline. General framework licensing research need not delay implementation. Release clearance remains conditional upon actual package restoration, inspection of exact native binaries, complete applicable license texts and notices, and review of the selected Windows runtime distribution. No exact BaoJack executable or complete restored package graph was inspected during the original audit.

### Source references

- [Avalonia 11.3.23 license](https://github.com/AvaloniaUI/Avalonia/blob/11.3.23/licence.md)
- [Avalonia package](https://www.nuget.org/packages/Avalonia/11.3.23)
- [Avalonia.Desktop package](https://www.nuget.org/packages/Avalonia.Desktop/11.3.23)
- [Avalonia telemetry](https://github.com/AvaloniaUI/Avalonia/wiki/Telemetry)
- [Avalonia BuildServices](https://www.nuget.org/packages/Avalonia.BuildServices/11.3.2)
- [Avalonia commercial offerings](https://avaloniaui.net/)
- [MicroCom.Runtime](https://www.nuget.org/packages/MicroCom.Runtime/0.11.0)
- [Tmds.DBus.Protocol](https://www.nuget.org/packages/Tmds.DBus.Protocol/0.21.3)
- [.NET licensing information](https://github.com/dotnet/core/blob/main/license-information.md)
- [Original license appendix](licenseAppendix.md)
