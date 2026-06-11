import sys
import graphviz
import argparse
import os

clang_format_config = """
---
Language: Cpp
BasedOnStyle: Google

UseTab: Never
TabWidth: 4
ContinuationIndentWidth: 4
IndentWidth: 4
ColumnLimit: 120

AlignAfterOpenBracket: DontAlign
AlignConsecutiveAssignments: false
AlignConsecutiveBitFields: false
AlignConsecutiveDeclarations: false
AlignConsecutiveMacros: false
AlignEscapedNewlines: false
AlignOperands: false
AlignTrailingComments: false

AllowAllArgumentsOnNextLine: false
AllowAllParametersOfDeclarationOnNextLine: false
AllowShortBlocksOnASingleLine: Always
AllowShortCaseLabelsOnASingleLine: false
AllowShortEnumsOnASingleLine: false
AllowShortFunctionsOnASingleLine: InlineOnly
AllowShortIfStatementsOnASingleLine: Never
AllowShortLoopsOnASingleLine: true 

AlwaysBreakAfterReturnType: None
AlwaysBreakBeforeMultilineStrings: true

BinPackArguments: false
BinPackParameters: false
BitFieldColonSpacing: None

BraceWrapping:
  AfterEnum: true
BreakBeforeBraces: Attach
BreakBeforeBinaryOperators: None
BreakBeforeTernaryOperators: false
BreakStringLiterals: false

ColumnLimit: 0

DeriveLineEnding: false
DerivePointerAlignment: false

IncludeBlocks: Preserve

IndentCaseBlocks: true
IndentCaseLabels: true
IndentExternBlock: NoIndent
IndentGotoLabels: false
IndentPPDirectives: None

KeepEmptyLinesAtTheStartOfBlocks: true

MaxEmptyLinesToKeep: 0

PointerAlignment: Left

QualifierAlignment: Right

SortIncludes: false

SpaceAfterCStyleCast: false
SpaceAfterLogicalNot: false
SpaceBeforeAssignmentOperators: true
SpaceBeforeParens: Never
SpaceBeforeRangeBasedForLoopColon: false
SpaceBeforeSquareBrackets: false
SpaceInEmptyBlock: true
SpaceInEmptyParentheses: false
SpacesInCStyleCastParentheses: false
SpacesInConditionalStatement: false
SpacesInContainerLiterals: false
SpacesInParentheses: false
SpacesInSquareBrackets: false
"""

def create_structure(struct_name, data_type, struct_members):
    node_param = '''<<TABLE border="1" cellpadding="2" cellspacing="-1">\n'''
    node_param = node_param + f'''        <TR><TD bgcolor="#DFFF00" COLSPAN="2">{struct_name}</TD></TR>\n'''

    field_marker_count = 0
    for idx in range(0, len(data_type)):
        # HTML doesn't take `<` and `>` character directly so we need to replace with
        # special HTML code to print that
        if('<' in struct_members[idx]):
            struct_members[idx] = struct_members[idx].replace('<', "&lt;")
        if('>' in struct_members[idx]):
            struct_members[idx] = struct_members[idx].replace('>', "&gt;")

        temp = f'''        <TR>
            <TD bgcolor="#EBF5FB " align="left" PORT="m{field_marker_count}">{data_type[idx]}</TD>
            <TD bgcolor="#EBF5FB " align="left">{struct_members[idx]}</TD>
        </TR>\n'''

        node_param = node_param + temp
        field_marker_count = field_marker_count + 1
    node_param = node_param + '''</TABLE>>'''
    #print(node_param)
    struct.node(struct_name, node_param)
    return None

def parse_enum_definition(line_start):
    enum_name = ""
    field_markers = []
    enum_members = []
    idx = 0

    for line_num in range(line_start, src_file_len):
        line = src_file_content[line_num].strip("\r\n ")

        # ignore the empty line
        if(not len(line)):
            continue

        # ignore comments
        if("/" in line[0] or "*" in line[0]):
            continue

        # ignore the struct base name
        if("typedef enum" in line or "{" in line):
            continue

        if(not "}" in line):
            if(',' in line):
                enum_member = line.split(",", 1)[0]
            else:
                enum_member = line.split("/", 1)[0].strip()

            enum_members.append(enum_member)
            field_markers.append("m" + str(idx))
            idx += 1

        if("}" in line):
            temp_enum_name = ""
            temp_line_num = line_num
            temp_line = src_file_content[temp_line_num].strip("\r\n ")

            while( not ";" in temp_line):
                temp_enum_name += temp_line.split("}")[-1].strip()
                temp_line_num += 1
                temp_line = src_file_content[temp_line_num].strip("\r\n ")

            temp_enum_name += temp_line.split(";", 1)[0].split("}")[-1]
            enum_name = temp_enum_name
            break

    # Create a structure template
    create_structure(enum_name, field_markers, enum_members)

    # Store it in global variable
    obj_list[enum_name] = {
                            "data_type_list"  : field_markers,
                            "obj_member_list" : enum_members
                          }
    return None

def parse_include_file(line_num):
    line = src_file_content[line_num].strip("\r\n ")
    if("<" in line and ">" in line):
        line = line.split("<", 1)[-1].split(">")[0]
    elif("\"" in line):
        line = line.split("\"", 1)[-1].split("\"")[0]
    file_dependancies[os.path.basename(src_file)].append(os.path.basename(line))
    return None

def parse_struct_definition(line_start):
    struct_name = ""
    data_type = []
    struct_members = []
    # Here the order of qualifiers is important don't change it
    struct_mem_qualifiers = [
        "const ",
        "volatile ",
        "signed ",
        "unsigned ",
        "long ",
        "short "
    ]
    is_union_found = False

    for line_num in range(line_start, src_file_len):
        line = src_file_content[line_num].strip("\r\n ")

        # ignore the empty line
        if(not len(line)):
            continue

        # ignore comments
        if("/" in line[0] or "*" in line[0] or "#" in line[0]):
            continue

        # Capture the structure pointer
        if("typedef struct" in line and "*" in line and ";" in line):
            struct_name = line.split(";", 1)[0].split("*")[-1].strip()
            data_type.append("structure pointer typedef")
            struct_members.append(line.split(struct_name, 1)[0].split("typedef")[-1].strip())
            break

        # Track the union of structure members
        if("union" in line):
            is_union_found = True
            continue

        # ignore the struct base name
        if("typedef struct" in line or "{" in line):
            continue

        # Capture the structure members
        if(not "}" in line):
            dtype         = ""
            qualifiers    = []
            struct_member = line.split(";", 1)[0]

            print(parse_struct_definition.__name__ + " | Original struct member: " + struct_member)
            for each in struct_mem_qualifiers:
                if each in struct_member:
                    if each == "signed " and "unsigned " in struct_member:
                            qualifiers.append("unsigned ")
                            continue
                    if each not in qualifiers:
                        qualifiers.append(each)
            print(parse_struct_definition.__name__ + " | Qualifiers captured   : ", qualifiers)

            for each in qualifiers:
                if each in struct_member:
                    struct_member = struct_member.replace(each, " ")

            dtype = " ".join(qualifiers[:])
            dtype = dtype + " " + struct_member.strip(" ").split(" ", 1)[0]
            print(parse_struct_definition.__name__ + " | Data type captured    : " + dtype)

            member_name = struct_member.strip(" ").split(" ", 1)[-1]
            print(parse_struct_definition.__name__ + " | Member name captured  : " + member_name)

            data_type.append(dtype)
            if is_union_found:
                struct_members.append("union: " + member_name)
            else:
                struct_members.append(member_name)

        if("}" in line):
            #print(line)
            if(is_union_found):
                #print(line)
                is_union_found = False
                continue

            temp_struct_name = ""
            temp_line_num = line_num
            temp_line = src_file_content[temp_line_num].strip("\r\n ")

            while( not ";" in temp_line):
                temp_struct_name += temp_line.split("}")[-1].strip()
                temp_line_num += 1
                temp_line = src_file_content[temp_line_num].strip("\r\n ")

            temp_struct_name += temp_line.split(";", 1)[0].split("}")[-1]
            struct_name = temp_struct_name
            break
        print("")

    # Create a structure template
    create_structure(struct_name, data_type, struct_members)

    # Store it in global variable
    obj_list[struct_name] = {
                                "data_type_list"  : data_type,
                                "obj_member_list" : struct_members
                            }
    return None

def parse_func_ptr_definition(line_num):
    struct_name = ""
    data_type = []
    struct_members = []

    line = src_file_content[line_num].strip("\r\n ")
    func_ptr_syntax = line.split(";", 1)[0].split("typedef")[-1].strip()

    struct_name = func_ptr_syntax.split('(', 1)[-1].split(')', 1)[0].strip('*')
    data_type.append("Function pointer typedef")
    struct_members.append(func_ptr_syntax)

    # Create a structure template
    create_structure(struct_name, data_type, struct_members)

    # Store it in global variable
    obj_list[struct_name] = {
                                "data_type_list"  : data_type,
                                "obj_member_list" : struct_members
                            }
    return None

def parse_datatype_ptr_definition(line_num):
    struct_name = ""
    data_type = []
    struct_members = []

    line = src_file_content[line_num].strip("\r\n ")
    data_ptr_syntax = line.split(";", 1)[0].split("typedef")[-1].strip()

    struct_name = data_ptr_syntax.split('*', 1)[-1].strip()
    data_type.append("Data pointer typedef")
    struct_members.append(data_ptr_syntax)

    # Create a structure template
    create_structure(struct_name, data_type, struct_members)

    # Store it in global variable
    obj_list[struct_name] = {
                                "data_type_list"  : data_type,
                                "obj_member_list" : struct_members
                            }
    return None

def parse_int_datatype_definition(line_num):
    """
    Example line: typedef uint16_t Elf32_Half;

    output:
    +-------------+-------------+
    |        Elf32_Half         | <- struct_name
    +-------------+-------------+
    | Integer     |  uint16_t   |
    +-------------+-------------+
          ^              ^
          |              |
       data_type     struct_member
    """
    struct_name = ""
    data_type = []
    struct_members = []

    line = src_file_content[line_num].strip("\r\n ")
    int_data_syntax = line.split(";", 1)[0].split(" ")[1].strip()

    struct_name = line.split(";", 1)[0].split(" ")[-1].strip()
    data_type.append("Integer typedef")
    struct_members.append(int_data_syntax)

    # Create a structure template
    create_structure(struct_name, data_type, struct_members)

    # Store it in global variable
    obj_list[struct_name] = {
                                "data_type_list"  : data_type,
                                "obj_member_list" : struct_members
                            }
    return None

def parse_src_file(src_file_content, src_file_len):
    for line_num in range(0, src_file_len):
        line = src_file_content[line_num].strip("\r\n ")

        # ignore the empty line
        if(not len(line)):
            continue

        # ignore comments
        if("/" in line[0] or "*" in line[0]):
            continue

        # capture include files
        if("#include" in line):
            parse_include_file(line_num)

        # capture struct typedef
        if("typedef struct" in line):
            parse_struct_definition(line_num)

        # capture enum typedef
        if("typedef enum" in line):
            parse_enum_definition(line_num)

        # capture function pointer typedef
        if("typedef" in line and "(" in line and "*" in line and ")" in line):
            parse_func_ptr_definition(line_num)

        # capture any datatype pointer typedef
        elif("typedef" in line and "*" in line and not "struct" in line and not "enum" in line):
            parse_datatype_ptr_definition(line_num)

        # capture int datatype typedef
        elif("typedef" in line and "int" in line and not "struct" in line and not "enum" in line):
            parse_int_datatype_definition(line_num)
    return None

def generate_obj_relation():
    global obj_relation
    global obj_no_relation

    data_type_qualifiers = [
        "const ",
        "volatile ",
        "signed ",
        "unsigned ",
        "long ",
        "short "
    ]
    relation_tuple = ()
    obj_name_list = list(obj_list.keys())

    for obj_name in obj_name_list:
        print("**->" + obj_name)
        is_relation_found = False
        for key, value in obj_list.items():
            idx = 0
            for data_type in value["data_type_list"]:
                #print("Checking with " + data_type)

                # Remove qualifier incase if it present
                for qualifier in data_type_qualifiers:
                    if(qualifier in data_type):
                        data_type = data_type.replace(qualifier, "")

                if(obj_name.strip() == data_type.strip("* ")):
                    relation_tuple = (obj_name, key+":m"+str(idx))
                    obj_relation.append(relation_tuple)
                    is_relation_found = True
                    #print("__Match found for " + data_type.strip("* "))
                    #print(relation_tuple)
                idx += 1
        if(is_relation_found == False):
            obj_no_relation.append(obj_name)

    for each in obj_relation:
        print(each)
    return None

def generate_obj_relation_unified():
    global obj_relation_unified

    relation_tuple = ()

    # Collect all the structure name
    ref_struct_name_list = []
    for struct_obj_dict in obj_list_unified:
        ref_struct_name_list.extend(list(struct_obj_dict.keys()))
    
    # Map the structure if it is datatype in another structure
    for ref_struct_name_str in ref_struct_name_list:
        #print("--- --- Checking for " + ref_struct_name_str)
        for struct_obj_dict in obj_list_unified:
            for struct_name_str, struct_body_dict in struct_obj_dict.items():
                idx = 0
                for data_type in struct_body_dict["data_type_list"]:
                    if(ref_struct_name_str.strip() == data_type.strip("* ")):
                        #print("True for " + ref_struct_name_str + " in " + struct_name_str)
                        relation_tuple = (ref_struct_name_str, struct_name_str+":m"+str(idx))
                        obj_relation_unified.append(relation_tuple)
                    idx += 1
    return None

def get_files_from_directory(ip_dirname):
    global src_list
    if type(src_list) is str:
        src_list = []

    if not os.path.exists(ip_dirname):
        print("Directory not found")
        sys.exit(1)

    print("Identified the directory - " + ip_dirname)
    for roots, dirs, files in os.walk(ip_dirname):
        for src_file in files:
            if(".c" in src_file or ".h" in src_file):
                src_list.append(os.path.join(roots, src_file))
                print("File captured - " + os.path.join(roots, src_file))
            else:
                print("File ignored - " + os.path.join(roots, src_file))
    return None

def validate_cmd_line_args():
    # Here `src_list` will convert from string to list datatype
    global src_list

    if(ip_filename == "NULL" and src_list == "NULL" and ip_dirname == "NULL"):
        print("No inputs. Nothing todo")
        sys.exit(1)

    elif(ip_filename != "NULL" and src_list == "NULL" and ip_dirname == "NULL"):
        src_list = [ ip_filename ]

    elif(ip_filename == "NULL" and src_list != "NULL" and ip_dirname == "NULL"):
        if(not os.path.exists(src_list)):
            print("Error: list file(" + src_list + ") not found")
            sys.exit(1)

        list_file_content = open(src_list, 'r').readlines()
        src_list = []

        for each in list_file_content:
            each = each.strip("\r\n")
            if os.path.isfile(each):
                src_list.append(each)
            elif os.path.isdir(each):
                get_files_from_directory(each)
            else:
                print("Error: " + each + " not found in input list")
                sys.exit(1)

    elif(ip_filename == "NULL" and src_list == "NULL" and ip_dirname != "NULL"):
        get_files_from_directory(ip_dirname)

    else:
        print("Error: Use either -f <file_path> or -l <text_file_path> or -d <directory_path>")
        sys.exit(1)
    return None

def validate_src_file(src_file):
    if(not os.path.exists(src_file)):
        print("Error: " + src_file + " not found")
        sys.exit(1)

    if not os.path.isfile(src_file):
        print("Error: " + src_file + " is not a file")
        sys.exit(1)

    if(not ".h" in src_file and not ".c" in src_file):
        print("Error: " + src_file + " is not a .h or .c file")
        sys.exit(1)

    return None

def uncomment_src_file(src_file):
    src_file_extension        = src_file.split('.', 1)[-1]
    src_file_uncommented_path = os.path.join(output_dir_path,
                                             os.path.basename(src_file).split('.', 1)[0] + "_uncommented." + src_file_extension)

    os.system("gcc -fpreprocessed -dD -E " + src_file + " > " + src_file_uncommented_path)

    return src_file_uncommented_path, src_file_extension

def clang_format_src_file(src_file_uncommented_path):
    clang_config_file = open(os.path.join(os.getcwd(), ".clang-format"), "w")
    clang_config_file.write(clang_format_config)
    clang_config_file.close()

    # clang-format the uncommented file
    os.system("clang-format -i --style=file:.clang-format " + src_file_uncommented_path)

    return None

if __name__ == "__main__":

    #------------------- Get the input source file name ------------------------

    parser = argparse.ArgumentParser(description='Pass the input source')
    parser.add_argument('-f',
                        action="store",
                        dest='ip_filename',
                        help='Path to single source file name [Default=NULL]',
                        required=False,
                        default="NULL")
    parser.add_argument('-d',
                        action="store",
                        dest='ip_dirname',
                        help='Path to directory. [Default=NULL]',
                        required=False,
                        default="NULL")
    parser.add_argument('-l',
                        action="store",
                        dest='ip_list',
                        help='Path to the text file which has list of directories or source file names [Default=NULL]',
                        required=False,
                        default="NULL")
    parser.add_argument('-u',
                        action="store",
                        dest='unified',
                        help='Generate all the graph in single .pdf file [Default=true]',
                        required=False,
                        choices=["true", "false"],
                        default="true")
    parser.add_argument('-v',
                        action="store",
                        dest='verbose',
                        help='Keep all the intermediate file [Default=false]',
                        required=False,
                        choices=["true", "false"],
                        default="false")

    args          = parser.parse_args()
    ip_filename   = args.ip_filename
    ip_dirname    = args.ip_dirname
    src_list      = args.ip_list
    unified_graph = args.unified
    verbose       = args.verbose

    #-------------------- Validates the command line params --------------------

    validate_cmd_line_args()

    #--------------------------- Global variables ------------------------------

    """ Example:
    obj_list = {
                "obj_name1" : {
                                "data_type_list"  : [dt1, dt2, dtn],
                                "obj_member_list" : [m1, m2, mn]
                            },
                "obj_name2" : {
                                "data_type_list"  : [dt1, dt2, dtn],
                                "obj_member_list" : [m1, m2, mn]
                            },
            }
    """
    obj_list = {}

    """ TODO:
    Example:
    obj_list_unified = [ obj_list1, obj_list2, ... obj_listn]
    """
    obj_list_unified = []


    """ Example:
    obj_relation     = [
                        (src1, dst1:mx),
                        (src2, dst2:mx),
                        (src3, dst3:mx),
                        (srcn, dstn:mx),
                        ]
    """
    obj_relation = []
    obj_relation_backup = []
    obj_relation_unified = []

    """ Example:
    obj_no_relation     = ["src1", "src2", "src3", "srcn"]
    """
    obj_no_relation = []

    """ Example:
    file_dependancies = {
        "file_name_1" : [include_file_1, incldue_file_2, ... ],
        "file_name_2" : [include_file_1, incldue_file_2, ... ]
        ...
        "file_name_n" : [include_file_1, incldue_file_2, ... ]
    }
    """
    file_dependancies = {}

    output_dir_name = "generate_obj_connection_output"
    output_dir_path = os.path.join(os.getcwd(), output_dir_name)
    dot_file_name   = "obj_connection"
    dot_file_path   = os.path.join(output_dir_path, dot_file_name)
    dep_graph_file_name = "file_dependancy_graph"
    dep_graph_file_path = os.path.join(output_dir_path, dep_graph_file_name)

    #---------------------------- Graph properties -----------------------------

    if(unified_graph == "true"):
        struct = graphviz.Digraph('structs',
                                filename=dot_file_path,
                                node_attr={'shape': 'plaintext'})
        struct.attr(rankdir="LR")

    #-------------------------- Graph generation start -------------------------

    if(not os.path.exists(output_dir_path)):
        os.makedirs(output_dir_path)

    cluster_idx = 0
    for src_file in src_list:
        src_file = src_file.rstrip("\n")
        #print(src_file)

        # Check the input source file existence
        validate_src_file(src_file)

        # store the file name to create a file dependency graph
        file_dependancies[os.path.basename(src_file)] = []

        # Remove the comments in the input file
        src_file_uncommented_path, src_file_extension = uncomment_src_file(src_file)

        # Create clang-format config file
        clang_format_src_file(src_file_uncommented_path)

        # file variables
        src_file_content = open(src_file_uncommented_path, 'r').readlines()
        src_file_len     = len(src_file_content)

        if(unified_graph != "true"):
            dot_file_name = os.path.basename(src_file).split('.', 1)[0] + "_" + src_file_extension
            dot_file_path = os.path.join(output_dir_path, dot_file_name)
            struct = graphviz.Digraph('structs',
                                    filename=dot_file_path,
                                    node_attr={'shape': 'plaintext'})
            struct.attr(rankdir="LR")

        # Parse the input source file
        parse_src_file(src_file_content, src_file_len)

        # create a relation within a module
        generate_obj_relation()
        #print(obj_relation)

        # NOTE: the subgraph name needs to begin with 'cluster' (all lowercase)
        #       so that Graphviz recognizes it as a special cluster subgraph
        with struct.subgraph(name='cluster_' + str(cluster_idx)) as cluster:
            cluster.attr(color='blue')
            for item in obj_no_relation:
                cluster.node(item)
            cluster.edges(obj_relation)
            cluster.attr(label=os.path.basename(src_file), fontsize='20', fontcolor='red', bgcolor="grey")
        cluster_idx += 1

        # Take a copy of cluster to generate the relation between multiple files
        # at later stage
        obj_list_unified.append(obj_list.copy())
        obj_relation_backup.extend(obj_relation.copy())

        # Clear the global variables for next file parsing
        obj_list.clear()
        obj_relation.clear()
        obj_no_relation.clear()

        # Clear the intermediate file
        if(verbose == "false"):
            os.remove(src_file_uncommented_path)
            os.remove(os.path.join(os.getcwd(), ".clang-format"))

        # Create a separate pdf file if unified_graph option is false
        if(unified_graph != "true"):
            struct.view()
            # Clear the intermediate .dot file
            if(verbose == "false"):
                os.remove(dot_file_path)
            else:
                os.rename(dot_file_path, dot_file_path + ".dot")

    # Create relation between multiple files
    generate_obj_relation_unified()
    #print(obj_relation_unified)
    for each_obj_relation_unified in obj_relation_unified:
        if(each_obj_relation_unified not in obj_relation_backup):
            point1, point2 = each_obj_relation_unified
            struct.edge(point1, point2)

    if(unified_graph == "true"):
        struct.view()
        if(verbose == "false"):
            os.remove(dot_file_path)
        else:
            os.rename(dot_file_path, dot_file_path + ".dot")

    #--------------- File dependancy graph generation start --------------------
    # NOTE: Install "graphviz interactive preview" extrention to preview the dot
    # file in VScode for better experience
    # `dotx` is linux program that also useful to preview dot files

    file_dependancy_digraph = graphviz.Digraph('fd_graph',
                            filename=dep_graph_file_path)
    file_dependancy_digraph.attr(rankdir="LR")

    # extract the each file name in single instance
    for base_file,include_files in file_dependancies.items():
        for include_file in include_files:
            file_dependancy_digraph.node(base_file, xlabel=str(len(include_files)), style="filled", fillcolor="green")
            file_dependancy_digraph.edge(include_file, base_file, arrowsize="0.5")

    file_dependancy_digraph.view()
    if(verbose == "false"):
        os.remove(dep_graph_file_path)
    else:
        os.rename(dep_graph_file_path, dep_graph_file_path + ".dot")
