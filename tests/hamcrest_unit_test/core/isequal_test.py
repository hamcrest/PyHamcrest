if __name__ == "__main__":
    import sys

    sys.path.insert(0, "..")
    sys.path.insert(0, "../..")

import unittest

from hamcrest import any_of, equal_to, greater_than
from hamcrest.core.core.isequal import IsEqual
from hamcrest_unit_test.matcher_test import MatcherTest

__author__ = "Jon Reid"
__copyright__ = "Copyright 2011 hamcrest.org"
__license__ = "BSD, see License.txt"


class IsEqualTest(MatcherTest):
    def testComparesObjectsUsingEquality(self):
        self.assert_matches("equal numbers", equal_to(1), 1)
        self.assert_does_not_match("unequal numbers", equal_to(1), 2)

    def testCanCompareNoneValues(self):
        self.assert_matches("None equals None", equal_to(None), None)

        self.assert_does_not_match("None as argument", equal_to("hi"), None)
        self.assert_does_not_match("None in equal_to", equal_to(None), "hi")

    def testHonorsArgumentEqImplementationEvenWithNone(self):
        class AlwaysEqual:
            def __eq__(self, obj):
                return True

        class NeverEqual:
            def __eq__(self, obj):
                return False

        self.assert_matches("always equal", equal_to(None), AlwaysEqual())
        self.assert_does_not_match("never equal", equal_to(None), NeverEqual())

    def testIncludesTheResultOfCallingToStringOnItsArgumentInTheDescription(self):
        argument_description = "ARGUMENT DESCRIPTION"

        class Argument:
            def __str__(self):
                return argument_description

        self.assert_description("a value equal to <ARGUMENT DESCRIPTION>", equal_to(Argument()))

    def testDescribesEqualityInsideACompoundMatcher(self):
        self.assert_description(
            "(a value equal to <3> or a value greater than <4>)",
            any_of(equal_to(3), greater_than(4)),
        )
        self.assert_description("(<3> or a value greater than <4>)", any_of(3, greater_than(4)))

    def testDescribesAnInstanceRestoredFromItsOriginalState(self):
        matcher = IsEqual.__new__(IsEqual)
        matcher.object = 3
        self.assert_description("<3>", matcher)

    def testReturnsAnObviousDescriptionIfCreatedWithANestedMatcherByMistake(self):
        inner_matcher = equal_to("NestedMatcher")
        self.assert_description(
            "a value equal to <a value equal to 'NestedMatcher'>", equal_to(inner_matcher)
        )

    def testSuccessfulMatchDoesNotGenerateMismatchDescription(self):
        self.assert_no_mismatch_description(equal_to("hi"), "hi")

    def testMismatchDescriptionShowsActualArgument(self):
        self.assert_mismatch_description("was 'bad'", equal_to("good"), "bad")

    def testDescribeMismatch(self):
        self.assert_describe_mismatch("was 'bad'", equal_to("good"), "bad")

    def testEqualToWithEqualBytes(self):
        self.assert_matches("equal for b", equal_to("a"), "a")

    def testNotEqualToWithEqualBytes(self):
        self.assert_does_not_match("equal for b", equal_to("a"), "b")

    def testByteInequalityDescription(self):
        self.assert_mismatch_description("was <{0!r}>".format(b"b"), equal_to(b"a"), b"b")


if __name__ == "__main__":
    unittest.main()
