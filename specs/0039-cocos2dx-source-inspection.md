# 0039: Cocos2d-x source inspection

English | [简体中文](0039-cocos2dx-source-inspection.zh-CN.md)

`inspect-cocos2dx --source PROJECT --output NEW_DIRECTORY [--summary]` inventories exactly one `Classes/` or `src/Classes/` tree offline. Require Cocos header evidence and reject linked/reparse inputs. Bound each source/header to 8 MiB, total text to 64 MiB and traversal to 20,000 entries. Bound class candidates to 256 per file, constants to 1,024 per class and qualified method candidates to 4,096 per file.

Preserve source hashes, original text and individually addressable method/class evidence, includes, entry/scheduler/input hints and literal resource hints. Scalar integer evaluation accepts bounded unsuffixed decimal arithmetic with C++ truncating division and no signed 32-bit overflow. Unresolved, volatile or constructor-overridden constants retain uncertainty rather than fabricated values. Source version comes from supplied metadata; absent versions remain unknown.

Evidence is lexical, not a full C++ AST, resolved call graph or gameplay conversion. Macros, templates, overloads, inherited state and in-class definitions need additional context. No source engine, compiler, network or model is executed.

Require fresh independent output, preserve source bytes and publish atomically. Failures clean owned staging and retain existing user files. Preserve a supplied root LICENSE and its hash. Summary output contains status, report path and counts; saved evidence is unchanged.

Synthetic checks cover source/method extraction, comment/string masking, CRLF locations, unsafe constants, output isolation, oversized and linked inputs, notice preservation and unrelated-directory CLI execution. Inspection success does not establish engine execution or source/target behavioral parity.
