from typing import Generic, Optional, Sequence, TypeVar, Union

from hamcrest.core.base_matcher import BaseMatcher
from hamcrest.core.description import Description
from hamcrest.core.helpers.wrap_matcher import wrap_matcher
from hamcrest.core.matcher import Matcher

__author__ = "Jon Reid"
__copyright__ = "Copyright 2011 hamcrest.org"
__license__ = "BSD, see License.txt"

T = TypeVar("T")


class MatchInAnyOrder(Generic[T]):
    """One-to-one matching between sequence elements and matchers.

    A greedy left-to-right assignment is not enough: an element may
    satisfy several matchers while a later element satisfies only one
    of them (for example ``contains_inanyorder(anything(), equal_to(1))``
    against ``[1, 2]``).  This therefore computes a maximum bipartite
    matching (Kuhn's augmenting-path algorithm) instead.
    """

    def __init__(
        self, matchers: Sequence[Matcher[T]], mismatch_description: Optional[Description]
    ) -> None:
        self.matchers = list(matchers)
        self.mismatch_description = mismatch_description

    def matches(self, sequence: Sequence[T]) -> bool:
        # matcher index -> element index, for the current assignment
        assigned: dict[int, int] = {}

        def augment(element_index: int, seen: set[int]) -> bool:
            for matcher_index, matcher in enumerate(self.matchers):
                if matcher_index in seen or not matcher.matches(
                    sequence[element_index]
                ):
                    continue
                seen.add(matcher_index)
                if matcher_index not in assigned or augment(
                    assigned[matcher_index], seen
                ):
                    assigned[matcher_index] = element_index
                    return True
            return False

        unmatched = [
            index for index in range(len(sequence)) if not augment(index, set())
        ]

        if not unmatched and len(assigned) == len(self.matchers):
            return True

        if self.mismatch_description:
            if unmatched:
                self.mismatch_description.append_text(
                    "not matched: "
                ).append_description_of(sequence[unmatched[0]])
            else:
                remaining = [
                    matcher
                    for index, matcher in enumerate(self.matchers)
                    if index not in assigned
                ]
                self.mismatch_description.append_text("no item matches: ").append_list(
                    "", ", ", "", remaining
                ).append_text(" in ").append_list("[", ", ", "]", sequence)
        return False


class IsSequenceContainingInAnyOrder(BaseMatcher[Sequence[T]]):
    def __init__(self, matchers: Sequence[Matcher[T]]) -> None:
        self.matchers = matchers

    def matches(
        self, item: Sequence[T], mismatch_description: Optional[Description] = None
    ) -> bool:
        try:
            sequence = list(item)
            return MatchInAnyOrder(self.matchers, mismatch_description).matches(
                sequence
            )
        except TypeError:
            if mismatch_description:
                super(IsSequenceContainingInAnyOrder, self).describe_mismatch(
                    item, mismatch_description
                )
            return False

    def describe_mismatch(self, item: Sequence[T], mismatch_description: Description) -> None:
        self.matches(item, mismatch_description)

    def describe_to(self, description: Description) -> None:
        description.append_text("a sequence over ").append_list(
            "[", ", ", "]", self.matchers
        ).append_text(" in any order")


def contains_inanyorder(*items: Union[Matcher[T], T]) -> Matcher[Sequence[T]]:
    """Matches if sequences's elements, in any order, satisfy a given list of
    matchers.

    :param match1,...: A comma-separated list of matchers.

    This matcher is satisfied when a one-to-one correspondence can be
    established between the elements of the evaluated sequence and the
    given matchers, regardless of the order in which the elements appear.

    Any argument that is not a matcher is implicitly wrapped in an
    :py:func:`~hamcrest.core.core.isequal.equal_to` matcher to check for
    equality.

    """

    matchers = []
    for item in items:
        matchers.append(wrap_matcher(item))
    return IsSequenceContainingInAnyOrder(matchers)
