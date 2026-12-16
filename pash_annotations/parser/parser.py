from typing import Set, Literal, List, Dict

import shlex
from pash_annotations.datatypes.BasicDatatypes import FlagOption, Flag, Option, Operand, FileName, ArgStringType
from pash_annotations.datatypes.CommandInvocationInitial import CommandInvocationInitial
from pash_annotations.parser.util_parser import get_json_data


def parse(command) -> CommandInvocationInitial:

    # split all terms (command, flags, options, arguments, operands)
    parsed_elements_list : list[str] = shlex.split(command)

    cmd_name: str = parsed_elements_list[0]
    json_data = get_json_data(cmd_name)
    # TODO: if there is an element "\n", we lose the quotation marks currently

    set_of_all_flags: Set[str] = get_set_of_all_flags(json_data)
    dict_flag_to_primary_repr: Dict[str, str] = get_dict_flag_to_primary_repr(json_data)
    set_of_all_options: Set[str] = get_set_of_all_options(json_data)
    dict_option_to_primary_repr: Dict[str, str] = get_dict_option_to_primary_repr(json_data)
    # dict_option_to_class_for_arg: Dict[str, WhichClassForArg] = get_dict_option_to_class_for_arg(json_data)

    # parse list of command invocation terms
    flag_option_list: List[FlagOption] = []
    i = 1
    while i < len(parsed_elements_list):
        potential_flag_or_option = parsed_elements_list[i]
        if potential_flag_or_option == '': # empty string counts as an operand
            break
        if potential_flag_or_option in set_of_all_flags:
            flag_name_as_string: str = dict_flag_to_primary_repr.get(potential_flag_or_option, potential_flag_or_option)
            flag: Flag = Flag(flag_name_as_string)
            flag_option_list.append(flag)
        elif (potential_flag_or_option in set_of_all_options) and ((i+1) < len(parsed_elements_list)):
            option_name_as_string: str = dict_option_to_primary_repr.get(potential_flag_or_option, potential_flag_or_option)
            option_arg_as_string: str = parsed_elements_list[i+1]
            option = Option(option_name_as_string, option_arg_as_string)
            flag_option_list.append(option)
            i += 1  # since we consumed another term for the argument
        elif (attached := attached_option_value(potential_flag_or_option, set_of_all_options)) is not None:
            # the value is attached to its option (`head -n1`, `cut -d,`, `--lines=1`, `head -5`);
            # without this the word ended option parsing and became an operand
            opt, val = attached
            flag_option_list.append(Option(dict_option_to_primary_repr.get(opt, opt), val))
        elif are_all_individually_flags(potential_flag_or_option, set_of_all_flags):
            for split_el in list(potential_flag_or_option[1:]):
                flag: Flag = Flag(f'-{split_el}')
                flag_option_list.append(flag)
        else:
            break  # next one is Operand, and we keep these in separate list
        i += 1

    # we would probably want to skip '--' but then the unparsed command could have a different meaning so we'd need to keep it
    # for now, omitted
    # if parsed_elements_list[i] == '--':
    #     i += 1

    operand_list = [Operand(operand_name) for operand_name in parsed_elements_list[i:]]

    return CommandInvocationInitial(cmd_name, flag_option_list, operand_list)


# def get_option_from_name_and_untyped_arg(dict_option_to_class_for_arg, option_arg_as_string, option_name_as_string):
#     option_arg_kind = dict_option_to_class_for_arg[option_name_as_string]
#     if option_arg_kind == WhichClassForArg.FILENAME:
#         option_arg = FileName(option_arg_as_string)
#     elif option_arg_kind == WhichClassForArg.ARGSTRING:
#         option_arg = ArgStringType(option_arg_as_string)
#     else:
#         raise Exception('unknown kind for option argument')
#     return Option(option_name_as_string, option_arg)
#

def get_set_of_all_flags(json_data) -> Set[str]:
    return get_set_of_all("flag", json_data)


def get_set_of_all_options(json_data) -> Set[str]:
    set_of_all: set[str] = set()
    for list_of_flags_or_options in json_data["option"]:
        for flag_or_option in list_of_flags_or_options[:-1]: # off by 1 due to what the argument is
            set_of_all.add(flag_or_option)
    return set_of_all


def get_set_of_all(flag_or_option_str: Literal["flag", "option"], json_data) -> Set[str]:
    set_of_all: set[str] = set()
    for list_of_flags_or_options in json_data[flag_or_option_str]:
        for flag_or_option in list_of_flags_or_options:
            set_of_all.add(flag_or_option)
    return set_of_all


def get_dict_flag_to_primary_repr(json_data):
    dict_flag_to_primary_repr: Dict[str, str] = dict()
    for list_of_equiv_flag_repr in json_data["flag"]:
        for i in range(1, len(list_of_equiv_flag_repr)):
            dict_flag_to_primary_repr[list_of_equiv_flag_repr[i]] = list_of_equiv_flag_repr[0]
    return dict_flag_to_primary_repr

def get_dict_option_to_primary_repr(json_data):
    dict_option_to_primary_repr: Dict[str, str] = dict()
    for list_of_equiv_flag_repr in json_data["option"]:
        for i in range(1, len(list_of_equiv_flag_repr) - 1):    # last one contains type
            dict_option_to_primary_repr[list_of_equiv_flag_repr[i]] = list_of_equiv_flag_repr[0]
    return dict_option_to_primary_repr

# moved ot IOInfoGenerator
# def get_dict_option_to_class_for_arg(json_data) -> Dict[str, WhichClassForArg]:
#     dict_option_to_class_for_arg: Dict[str, WhichClassForArg] = dict()
#     for option_data in json_data["option"]:
#         option_name = option_data[0]
#         option_arg_type = option_data[-1]
#         # TODO: move this to input-output annotator with list and "" for which to check (check other commands) and add access kind
#         if option_arg_type == 'FILE' or option_arg_type == 'GLOB' or option_arg_type == 'DIR':
#             # for now, we do not allow to have '-' for stdin in option arguments
#             dict_option_to_class_for_arg[option_name] = WhichClassForArg.FILENAME
#         else:
#             dict_option_to_class_for_arg[option_name] = WhichClassForArg.ARGSTRING
#     return dict_option_to_class_for_arg

def attached_option_value(word, set_of_all_options):
    """Split a word whose option value is attached: `-n1`, `-d,`, `-f1`, `--lines=1`, and the
    historical `-5` for a command with an `-n` option (head, tail). Returns (option, value) or None.
    Exact matches against the flag and option tables are tried before this."""
    if len(word) < 2 or word[0] != '-' or word == '--':
        return None
    if word.startswith('--'):
        if '=' in word:
            opt, val = word.split('=', 1)
            if opt in set_of_all_options:
                return opt, val
        return None
    if len(word) > 2 and word[:2] in set_of_all_options:
        return word[:2], word[2:]
    if word[1:].isdigit() and '-n' in set_of_all_options:
        return '-n', word[1:]
    return None


def are_all_individually_flags(potential_flag_or_option, set_of_all_flags):
    if potential_flag_or_option[0] != '-' or potential_flag_or_option == '-':
        return False
    return all(f'-{split_el}' in set_of_all_flags for split_el in list(potential_flag_or_option[1:]))
#
# class WhichClassForArg(Enum):
#     FILENAME = 'filename'
#     ARGSTRING = 'argstring'
