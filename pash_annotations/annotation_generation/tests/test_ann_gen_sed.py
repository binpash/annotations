from pash_annotations.annotation_generation.annotation_generators.ParallelizabilityInfoGeneratorSed import (
    ParallelizabilityInfoGeneratorSed,
)
from pash_annotations.datatypes.BasicDatatypes import Operand
from pash_annotations.datatypes.CommandInvocationInitial import CommandInvocationInitial


class QuotedArgument:
    """Small Arg-like stand-in to keep annotations independent of Shasta."""

    def __init__(self, value: str) -> None:
        self.value = value

    def __str__(self) -> str:
        return f'"{self.value}"'

    def to_unquoted_string(self) -> str:
        return self.value


class DynamicArgument:
    """Stand-in for an Arg whose value depends on shell runtime expansion."""

    def __str__(self) -> str:
        return '"${TOOL}"'

    def to_unquoted_string(self):
        return None


def test_sed_generator_reads_quoted_substitution_script_without_quotes() -> None:
    for script in ("s/d/x/", "s/q/x/"):
        invocation = CommandInvocationInitial(
            "sed",
            [],
            [Operand(QuotedArgument(script))],
        )
        generator = ParallelizabilityInfoGeneratorSed(invocation)

        assert generator.get_first_operand_name_as_string() == script
        generator.generate_info()
        assert len(generator.get_info().parallelizer_list) == 2


def test_sed_generator_keeps_legacy_string_operands_supported() -> None:
    invocation = CommandInvocationInitial("sed", [], [Operand("s/d/x/")])
    generator = ParallelizabilityInfoGeneratorSed(invocation)

    assert generator.get_first_operand_name_as_string() == "s/d/x/"
    generator.generate_info()
    assert len(generator.get_info().parallelizer_list) == 2


def test_sed_generator_does_not_parallelize_unknown_dynamic_operand() -> None:
    invocation = CommandInvocationInitial("sed", [], [Operand(DynamicArgument())])
    generator = ParallelizabilityInfoGeneratorSed(invocation)

    assert generator.get_first_operand_name_as_string() is None
    assert not generator.does_first_operand_start_with("s")
    assert not generator.does_first_operand_contain("d")

    generator.generate_info()
    assert len(generator.get_info().parallelizer_list) == 0


def test_sed_generator_handles_missing_positional_operand_conservatively() -> None:
    invocation = CommandInvocationInitial("sed", [], [])
    generator = ParallelizabilityInfoGeneratorSed(invocation)

    generator.generate_info()
    assert len(generator.get_info().parallelizer_list) == 0
