from pash_annotations.util_flag_option import make_arg_simple
from pash_annotations.datatypes.BasicDatatypes import Operand
from pash_annotations.datatypes.CommandInvocationInitial import CommandInvocationInitial
from pash_annotations.parser.parser import parse

# Options whose value is attached to the option word. Before, such a word ended option parsing and it
# and every word after it became operands (input files), so the command had no standard input.


def test_head_attached_n():
    expected = CommandInvocationInitial("head", [make_arg_simple(["-n", "1"])], [])
    assert parse("head -n1") == expected


def test_head_number_only():
    expected = CommandInvocationInitial("head", [make_arg_simple(["-n", "15"])], [])
    assert parse("head -15") == expected


def test_head_long_option_with_equals():
    expected = CommandInvocationInitial("head", [make_arg_simple(["-n", "3"])], [Operand("in.txt")])
    assert parse("head --lines=3 in.txt") == expected


def test_cut_attached_delimiter_and_field():
    expected = CommandInvocationInitial("cut", [make_arg_simple(["-d", ","]), make_arg_simple(["-f", "1"])], [])
    assert parse("cut -d, -f1") == expected


def test_cut_separate_values_unchanged():
    expected = CommandInvocationInitial("cut", [make_arg_simple(["-d", ","]), make_arg_simple(["-f", "1"])], [])
    assert parse("cut -d , -f 1") == expected


def test_tail_n_is_an_option():
    expected = CommandInvocationInitial("tail", [make_arg_simple(["-n", "1"])], [])
    assert parse("tail -n 1") == expected


def test_awk_assign_and_field_separator():
    expected = CommandInvocationInitial("awk", [make_arg_simple(["-v", "OFS=\t"]), make_arg_simple(["-F", ","])],
                                        [Operand("{print $2,$1}")])
    assert parse("awk -v OFS='\t' -F , '{print $2,$1}'") == expected


def test_combined_flags_unchanged():
    expected = CommandInvocationInitial("sort", [make_arg_simple(["-r"]), make_arg_simple(["-n"])], [Operand("in.txt")])
    assert parse("sort -rn in.txt") == expected


def test_unknown_word_still_ends_options():
    expected = CommandInvocationInitial("head", [], [Operand("-x1"), Operand("in.txt")])
    assert parse("head -x1 in.txt") == expected
