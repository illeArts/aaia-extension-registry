# AAIA Extension Registry

Public registry of AAIA extensions (modules, plugins, connectors, themes, language packs).  
AAIAS kann dieses Registry nutzen, um Community-Extensions zu entdecken und zu installieren.

---

## Extension Types

| Type | Ausführbarer Code | Beschreibung | minHostVersion |
|------|:-----------------:|--------------|:--------------:|
| `module` | ✅ | First-Party Servermodul (AAIAS-seitig) | 2.0.0+ |
| `plugin` | ✅ | Third-Party Erweiterung (Client- oder Server-seitig) | 2.0.0+ |
| `connector` | ✅ | Verbindet externe Dienste / MCP-Endpunkte | 3.0.0+ |
| `theme` | ❌ | Visuelles Theme — kein ausführbarer Code | 2.0.0+ |
| `language-pack` | ❌ | Sprachpaket — kein ausführbarer Code | 2.0.0+ |

---

## Trust & Risk

### trustLevel — Extension Trust (Marketplace-Kontext)

> ⚠ **Nicht verwechseln** mit `DeviceTrustStatus` (Security Pairing).  
> Extension Trust und Device Trust sind völlig getrennte Domänen.

| Wert | Bedeutung |
|------|-----------|
| `Official` | First-Party, von AndreAIAgent GmbH signiert |
| `Verified` | Geprüfte Community-Extension |
| `Community` | Unverifizierte Community-Extension (Standardwert) |
| `Unverified` | Noch nicht geprüft |

### riskLevel

| Wert | Bedeutung |
|------|-----------|
| `Low` | Keine sensiblen Berechtigungen |
| `Medium` | Lesezugriff auf Nutzerdaten |
| `High` | Schreibzugriff oder Netzwerkzugriff |
| `Critical` | Systemnahe Aktionen |

---

## Registry-Datei-Format (V3)

```json
{
  "id":             "com.example.my-connector",
  "displayName":    "My Connector",
  "version":        "1.0.0",
  "kind":           "connector",
  "author":         "Your Name",
  "description":    "Connects to external service XYZ.",
  "repositoryUrl":  "https://github.com/yourname/yourrepo",
  "downloadUrl":    "https://github.com/yourname/yourrepo/releases/download/v1.0.0/my-connector.zip",
  "tags":           ["api", "integration"],
  "supportedPlatforms": ["all"],
  "minHostVersion": "3.0.0",
  "trustLevel":     "Community",
  "riskLevel":      "Low",
  "license":        "MIT"
}
```

### V2-kompatibles Format (Module/Plugins auf 2.x Hosts)

```json
{
  "id":             "com.example.my-module",
  "displayName":    "My Module",
  "version":        "1.0.0",
  "kind":           "Module",
  "author":         "Your Name",
  "description":    "What this module does.",
  "repositoryUrl":  "https://github.com/yourname/yourrepo",
  "downloadUrl":    "https://github.com/yourname/yourrepo/releases/download/v1.0.0/my-module.zip",
  "tags":           ["automation"],
  "supportedPlatforms": ["all"],
  "minHostVersion": "2.0.0",
  "license":        "MIT"
}
```

> V2-Einträge ohne `trustLevel`/`riskLevel` bleiben gültig.  
> `minHostVersion: "3.0.0"` ist nur für Extensions mit V3-Features erforderlich.

---

## Verzeichnisstruktur

```
registry/
  index.json           ← Registry-Index (alle Typen)
  modules/             ← First-Party Servermodule
  plugins/             ← Third-Party Plugins
  connectors/          ← Externe Dienst-Connectoren (V3+)
  themes/              ← Visuelle Themes
  language-packs/      ← Sprachpakete
```

---

## Für Entwickler — Extension veröffentlichen

1. Repository forken
2. JSON-Datei in das passende Unterverzeichnis legen (z. B. `registry/connectors/com.example.my-connector.json`)
3. Dateiname muss der Extension-ID entsprechen
4. Pull Request öffnen — wird geprüft und gemergt

---

## Drei getrennte Trust-Domänen (Pflichtlektüre)

AAIA unterscheidet strikt zwischen:

| Domäne | Enum | Kontext |
|--------|------|---------|
| **Extension Trust** | `TrustLevel` (Official/Verified/Community/Unverified) | Marketplace-Lizenzierung |
| **Device Trust** | `DeviceTrustStatus` (Pending/Trusted/Revoked/Expired) | Security Pairing |
| **Marketplace License** | Separat (Lizenztoken) | NuGet / Registry |

Diese drei Konzepte dürfen **nie vermischt** werden.

---

## License

MIT

---

## Migrationsleitfaden — Permission Contract v0.7.2

Mit Vertragsversion **v0.7.2** (`contracts/permission-contract.v0.7.2.json`) wurden die kanonischen Permission-IDs verbindlich festgeschrieben.

### Was sich geändert hat

| Bereich | Vor v0.7.2 | Ab v0.7.2 |
|---------|-----------|-----------|
| Permission-IDs | inkonsistent / fehlend | 9 stabile IDs im Vertrag |
| Schema | `additionalProperties: true` | `additionalProperties: false` |
| `contractVersion` | optional | **Pflichtfeld** |
| SDK-Mindestversion | — | `AAIA.Shared.Contracts >= 2.2.1` |
| Unbekannte Permissions | toleriert | `deny` (fail-closed) |

### Schritte für Extension-Autoren

1. **`contractVersion: "0.7.2"`** in den Registry-Eintrag aufnehmen — das Feld ist jetzt Pflicht.
2. **`permissions`-Array** auf die 9 kanonischen IDs prüfen (s. unten). Eigene oder veraltete IDs werden vom Schema abgelehnt.
3. **SDK-Version** auf `AAIA.Shared.Contracts >= 2.2.1` anheben und `AaiaPermissions.V3.*`-Konstanten verwenden statt Strings.
4. **`minSdkPackageVersion: "2.2.1"`** optional im Eintrag angeben.

### Kanonische Permission-IDs (v0.7.2)

```
duki.observe    duki.analyze    duki.work       duki.communicate
duki.admin      duki.approve
email.read      email.reply-draft               email.send
```

### Validierung lokal ausführen

```bash
python3 scripts/validate-contracts.py
```

Gibt `OK` aus wenn contract, schema und (sofern vorhanden) registry/index.json konsistent sind. Schlägt fehl wenn ein Eintrag unbekannte Permissions oder Kinds enthält.
