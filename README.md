# CAnalyzer

Visualize C source code structures and file dependencies using Graphviz.

CAnalyzer parses C header (`.h`) and source (`.c`) files, extracts:

- Structures (`typedef struct`)
- Enumerations (`typedef enum`)
- Function pointer typedefs
- Data pointer typedefs
- Integer typedefs
- Object relationships
- Cross-file object references
- Include file dependencies

and generates Graphviz diagrams that can be exported to PDF for architecture visualization.

# Feature

## Cross-File Relationship Detection

When multiple files are provided, the tool detects relationships across modules.

Example:

```
config.h
device.h
driver.h
```

and generates a unified architecture graph.


## File Dependency Graph

Parses:

```c
#include "config.h"
#include "device.h"
```

and generates dependency diagrams.

Example:

```
config.h ---> device.c
device.h ---> device.c
```


# Requirements

## Python Packages

```bash
pip install graphviz
```

## System Packages

### Ubuntu

```bash
sudo apt install graphviz
sudo apt install clang-format
sudo apt install gcc
```

### Verify Installation

```bash
dot -V
clang-format --version
gcc --version
```


# Usage

## Single Source File

```bash
python3 generate_obj_connection.py \
    -f my_file.h
```


## Directory

Process all `.c` and `.h` files recursively.

```bash
python3 generate_obj_connection.py \
    -d ./source
```


## List File

Create a text file:

```txt
project/module1
project/module2
project/include/common.h
```

Run:

```bash
python3 generate_obj_connection.py \
    -l input_list.txt
```


# Command Line Options

| Option | Description |
|----------|-------------|
| `-f` | Single source/header file |
| `-d` | Source directory |
| `-l` | Text file containing source paths |
| `-u` | Unified graph (`true/false`) |
| `-v` | Keep intermediate files (`true/false`) |


## Unified Graph

Default:

```bash
-u true
```

Produces:

- Single PDF
- Multiple file relationships
- Complete architecture view

Example:

```bash
python3 generate_obj_connection.py \
    -d ./src \
    -u true
```

## Separate Graphs

```bash
python3 generate_obj_connection.py \
    -d ./src \
    -u false
```

Generates one graph per source file.


## Verbose Mode

Keep intermediate files.

```bash
python3 generate_obj_connection.py \
    -d ./src \
    -v true
```

Preserves:

- uncommented source files
- Graphviz `.dot` files
- formatting artifacts

Useful for debugging parser behavior.

# Generated Output

Output directory:

```text
generate_obj_connection_output/
```

Contains:

```text
obj_connection.pdf
file_dependancy_graph.pdf
```

Verbose mode additionally stores:

```text
obj_connection.dot
file_dependancy_graph.dot
```
