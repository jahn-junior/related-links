# related-links

related-links adds functionality to Sphinx that allows adding related links on a per-page basis, supporting both Discourse topic links and custom related URLs.

## Basic usage

### Adding Discourse links

Configure the Discourse prefix in your `conf.py`:

```python
html_context = {
    "discourse_prefix": "https://discuss.linuxcontainers.org/t/"
}
```

Add topic IDs to page metadata:

```yaml
---
discourse: 12033,13128
---
```

### Adding custom related links

Add URLs to page metadata:

```yaml
---
relatedlinks: https://www.example.com, https://www.google.com
---
```

## Project setup

related-links is published on PyPI and can be installed with:

```bash
pip install related-links
```

After adding related-links to your Python project, update your Sphinx's conf.py file to
include related-links as one of its extensions:

```python
extensions = [
    "related_links"
]
```

## Community and support

You can report any issues or bugs on the project's [GitHub
repository](https://github.com/canonical/related-links).

related-links is covered by the [Ubuntu Code of
Conduct](https://ubuntu.com/community/ethos/code-of-conduct).

## License and copyright

related-links is released under the [GPL-3.0 license](LICENSE).

© 2025 Canonical Ltd.
