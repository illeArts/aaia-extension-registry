# AAIA Extension Registry

Public registry of AAIA modules and plugins.  
AAIAS can query this registry to discover and install community extensions.

## For users

Browse available extensions in [`registry/`](registry/).

## For developers — publish your extension

1. Fork this repository
2. Add a JSON file to `registry/modules/` or `registry/plugins/`
3. File name must match your extension ID: `com.example.my-module.json`
4. Open a Pull Request — it will be reviewed and merged

## Registry file format

```json
{
  "id":           "com.example.my-module",
  "displayName":  "My Module",
  "version":      "1.0.0",
  "kind":         "Module",
  "author":       "Your Name",
  "description":  "What this module does.",
  "repositoryUrl": "https://github.com/yourname/yourrepo",
  "downloadUrl":  "https://github.com/yourname/yourrepo/releases/download/v1.0.0/my-module.zip",
  "tags":         ["automation", "network"],
  "supportedPlatforms": ["all"],
  "minHostVersion": "2.0.0",
  "license":      "MIT"
}
```

## License

MIT
