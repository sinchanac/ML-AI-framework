# OpenTitan Source Provenance

The project’s static RTL extraction was performed against the public OpenTitan repository below.

- Repository: https://github.com/lowRISC/opentitan.git
- Commit: `0565e16c34a7115f54d5839d61dc9570f66e6848`

To retrieve the matching revision on a receiving system, from the extracted package root run:

```bash
mkdir -p external
git clone https://github.com/lowRISC/opentitan.git external/opentitan
git -C external/opentitan checkout 0565e16c34a7115f54d5839d61dc9570f66e6848
```

The external repository is not embedded in the mail-sized package because it is a separately licensed, publicly available 314 MB source tree. The project-authored scripts, selected RTL-hierarchy features, graph artefacts, measured campaign records, and all generated evidence are included in the package.
