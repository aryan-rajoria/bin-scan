# Bin-Scan: Binary Software Composition Analysis Database

## Description

Bin-Scan is a project focused on building a comprehensive database for Binary Software Composition Analysis (BSCA). Analyzing the libraries and frameworks used within compiled binary files is crucial for software security, yet often challenging. This project aims to improve visibility into binary components to help mitigate supply chain risks associated with vulnerable or outdated libraries.

The database is constructed by systematically compiling a large number of software projects (using Arch Linux packages as a base), extracting the resulting binaries, and analyzing them using static (e.g., `lief`, `objdump`) and dynamic (e.g., `angr`) analysis techniques. The extracted information is stored in a queryable SQLite database file.

## Motivation

Existing BSCA tools often face limitations, particularly with:
* **Granularity:** Difficulty identifying statically linked code or small snippets if relying only on file-level analysis. Bin-Scan focuses on symbol-level granularity.
* **Stripped Binaries:** Performance degradation when symbol tables are removed. Bin-Scan explores methods potentially more resilient to stripping.
* **Scale & Transparency:** Commercial tools can be black boxes, and open-source tools might face scaling challenges. Bin-Scan uses a transparent SQLite backend designed for scale.

## Features

* **Comprehensive Data:** Stores project metadata (name, version, PURL), binary metadata, function symbols (demangled), and instruction sequences.
* **Accessible Format:** Uses a single SQLite database file for easy access and querying.
* **Scalable Architecture:** Employs a multi-process, Docker-container-based pipeline for compiling and analyzing projects efficiently. Includes fault tolerance mechanisms.
* **Reproducibility:** Aims for reproducibility by freezing package versions within container environments.

## Database Schema Overview

* `Project`: Stores project metadata.
* `Binary`: Stores binary file metadata.
* `Symbol_names`: Contains function symbol names and instruction data.
* `Binary_symbols_link`: Links binaries to their symbols.
* *(Other tables like `System_calls`, `Protection_bit`, etc.)*

*(Refer to the Final Report for the detailed schema and system architecture diagram)*

## Potential Use Cases

The generated database can be used for:
* Generating Software Bills of Materials (SBOMs) for binary executables.
* Verifying the correctness of existing SBOMs.
* Training Machine Learning models for various binary analysis tasks.

## Evaluation

A preliminary evaluation was conducted using a naive symbol-matching tool (`bin-match`) on the Node.js binary. While the approach showed reasonable recall in identifying component libraries (around 60%), its precision was low due to the challenges in distinguishing direct, indirect, and transitive dependencies in compiled code.

## Limitations & Future Work

* **Database Quality:** Improve handling of complex or mangled symbol names.
* **Scanning Algorithms:** Develop more sophisticated algorithms beyond naive symbol matching to improve dependency detection accuracy.

This project serves as a foundation and dataset to support future research and development in the field of Binary Software Composition Analysis.