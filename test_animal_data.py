import unittest

from backend.animal_data import (
    ANIMAL_PROMPTS_BY_GROUP,
    classifier_animal_label,
    describe_animal,
    detector_animal_label,
)


class AnimalDataTests(unittest.TestCase):
    def test_known_label_has_cautious_profile(self):
        profile = describe_animal("bear")

        self.assertEqual(profile["common_name"], "Bear")
        self.assertEqual(profile["risk"], "Potentially dangerous")
        self.assertIn("Do not approach", profile["risk_note"])

    def test_label_lookup_is_case_insensitive(self):
        self.assertEqual(
            describe_animal("DOG")["scientific_name"],
            "Canis lupus familiaris",
        )

    def test_unrecognized_label_is_not_marked_safe(self):
        profile = describe_animal("narwhal")

        self.assertEqual(profile["risk"], "Unknown")
        self.assertIn("not covered", profile["information"])

    def test_classifier_resolves_tiger_instead_of_detector_guess(self):
        self.assertEqual(classifier_animal_label(292, "tiger"), "tiger")

    def test_classifier_maps_dog_breeds_to_dog(self):
        self.assertEqual(classifier_animal_label(207, "golden_retriever"), "dog")

    def test_classifier_resolves_camel_mislabeled_by_detector_as_horse(self):
        self.assertEqual(classifier_animal_label(354, "Arabian_camel"), "camel")
        self.assertEqual(describe_animal("camel")["common_name"], "Camel")

    def test_detector_maps_deer_prompts_to_deer_profile(self):
        self.assertEqual(detector_animal_label("white-tailed deer"), "deer")
        self.assertEqual(detector_animal_label("moose"), "deer")
        self.assertEqual(describe_animal("deer")["risk"], "Use caution")

    def test_detector_and_classifier_resolve_monkeys(self):
        self.assertEqual(detector_animal_label("monkey"), "monkey")
        self.assertEqual(detector_animal_label("chimpanzee"), "monkey")
        self.assertEqual(classifier_animal_label(373, "macaque"), "monkey")
        self.assertEqual(classifier_animal_label(379, "howler_monkey"), "monkey")
        self.assertEqual(describe_animal("monkey")["common_name"], "Monkey")

    def test_worldwide_prompt_groups_include_all_requested_animal_groups(self):
        self.assertEqual(
            set(ANIMAL_PROMPTS_BY_GROUP),
            {"mammal", "bird", "reptile", "amphibian", "invertebrate"},
        )
        self.assertEqual(detector_animal_label("butterfly"), "butterfly")
        self.assertEqual(describe_animal("butterfly")["risk"], "Unknown")


if __name__ == "__main__":
    unittest.main()
