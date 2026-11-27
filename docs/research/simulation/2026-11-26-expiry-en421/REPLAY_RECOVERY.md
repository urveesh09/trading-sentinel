<!-- EXPIRY_EN421_422_REFREEZE39 -->
## EN421–EN422 replay receipt correction

The first scoring process exited with a KeyError while exporting a B paid-add position. Its two complete files remain in the first local directory. The archived addition record has no initial-only action metadata. EN421 now exports that field as null while retaining its order journal, contract, clocks and fees. EN422 continues to require the exact bound action. Eight tests passed, including an actual archived paid addition. The first-freeze-v2.json receipt registers the correction before the new score.

Dev research only. Entry, exit, funding rules and the raw ancestor were preserved. No runtime configuration, migration, push or deployment.
