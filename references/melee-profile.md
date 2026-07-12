# Authoritative Melee compiler profile

Use MetroWerks CodeWarrior **GC/1.2.5n**. The analyzed executable has SHA-256:

```text
ccf4b465cec73b5aae9c5c5543dcf8cda8a62aba246f89e2e0b200d742f2e55c
```

Normal Melee translation units use these flags from `melee/configure.py` and generated `build.ninja`:

```text
-nowraplines
-cwd source
-Cpp_exceptions off
-proc gekko
-fp hardware
-align powerpc
-nosyspath
-fp_contract on
-O4,p
-multibyte
-enum int
-nodefaults
-inline auto
-pragma "cats off"
-pragma "warn_notinlined off"
-RTTI off
-str reuse
-DBUILD_VERSION=0
-DVERSION_GALE01
-maxerrors 1
-msgstyle std
-warn off
-i src
-i src/MSL
-i src/Runtime
-i extern/dolphin/include
-i src/melee
-i src/melee/ft/chara
-i src/sysdolphin
-lang=c
```

For isolated allocation probes, retain the code-generation-relevant subset:

```text
-nowraplines -Cpp_exceptions off -proc gekko -fp hardware -align powerpc
-fp_contract on -O4,p -multibyte -enum int -nodefaults -inline auto
-pragma "cats off" -pragma "warn_notinlined off" -RTTI off -str reuse -c
```

Do not generalize library-object behavior to game code:

- Runtime adds `-use_lmw_stmw on -str reuse,pool,readonly -common off`.
- MSL libc also changes string pooling and uses `-inline deferred`.
- MetroTRK uses GC/1.1p1 and different pool, sdata, and inline flags.
- Dolphin SDK objects can override settings such as `-fp_contract off`.

`-O4,p` includes optimization, peepholes, scheduling, and function optimization. Hold all of these fixed when attributing a difference to register coloring.

