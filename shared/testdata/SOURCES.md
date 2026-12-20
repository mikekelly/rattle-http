# Sources

The tests read no vector files of their own. They read rattle-mldsa's, in place, from Bazel's
copy of the `rattle_mldsa` module at the commit that MODULE.bazel pins
(`f36032f396461e2c6e6f765230f46ea36685694d`), under `bazel-shared/external/rattle_mldsa+/testdata/`,
which exists after any build. `tests/driver.py` checks each file's SHA-256 before use.
rattle-mldsa's SOURCES.md gives their origins and licences:

- NIST ACVP-Server, https://github.com/usnistgov/ACVP-Server, commit c719d09ba78c,
  `gen-val/json-files/` (ML-DSA-sigVer-FIPS204 and ML-DSA-sigGen-FIPS204). From the National
  Institute of Standards and Technology.
- C2SP Wycheproof, https://github.com/C2SP/wycheproof, commit cb2308fa39a7,
  `testvectors_v1/mldsa_65_verify_test.json`. Apache License 2.0.

```
c079f98addbde09bb8a577fa37683fa592a32e82ea116f1de21c91eda8c8c9bb  acvp/ML-DSA-sigVer-FIPS204-prompt.json
09404115e6ae01df4d7da39d26923f5e7d0f4f4aa8337968e06151ec322e4013  acvp/ML-DSA-sigVer-FIPS204-expectedResults.json
ba88872cab864233a00a440bd8702fc6592ab28c46f556d608c82e36a6b0d3b6  acvp/ML-DSA-sigGen-FIPS204-internalProjection.json
1ca235f61928421a173a171780beb00264ae9155dc33c52a11e1766cc7979034  wycheproof/mldsa_65_verify_test.json
```

The fixture entropy's names in the tests (`demo-1`, `demo-2`, the empty name, `capacity`) are
public test seeds.
