# mdcheck

![CI](https://github.com/himyulex/mdcheck/actions/workflows/ci.yml/badge.svg)

An offline Markdown linter. It reads your docs and reports broken relative
links, links to anchors that do not exist, duplicate headings and images with
no alt text. No network access, no dependencies, Python 3.10+.

## Install

```bash
pip install git+https://github.com/himyulex/mdcheck
```

## Usage

```bash
mdcheck README.md docs/
mdcheck docs/ --format json
mdcheck docs/ --ignore MD003
```

Example output:

```text
docs/setup.md:12: MD001 broken link 'install.md'
docs/setup.md:20: MD002 link to missing anchor '#configuration'

2 issue(s) in 4 file(s)
```

Exit codes: `0` clean, `1` issues found, `2` bad arguments or a missing path.
That makes it easy to use as a CI step.

## Rules

| Code  | What it reports                                              |
| ----- | ------------------------------------------------------------ |
| MD001 | A relative link points at a file or folder that is not there |
| MD002 | A link points at a heading anchor that does not exist        |
| MD003 | The same heading appears more than once in a file            |
| MD004 | An image has empty alt text                                  |

External links (`http://`, `https://`, `mailto:` and similar) are never
fetched or checked. Fenced code blocks and inline code are ignored.

## Limits

mdcheck understands inline links, images and `#` style headings. It does not
check reference-style links, HTML anchors or setext headings, and its anchor
slugs follow GitHub's rules, which other renderers may not match.

## Development

```bash
pip install -e ".[dev]"
python -m pytest
```

CI runs the tests on Python 3.10 to 3.13 and runs mdcheck on this README.

## Licence

MIT, see [LICENSE](LICENSE).
