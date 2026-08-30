"""Cross-role isotope label contracts, independent of rendered wording."""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = ROOT / ".collective/artifacts/accepted/atomic-analysis-manifests"
FAMILIES = {
    "dynamic-limit-isotope-delta-visualization": ("labels", ("all_observations", "multiple_observations"), "geom_text"),
    "seasonal-isotope-delta-visualization": ("selected_season_labels", ("selected_season_observations",), "geom_marquee"),
    "seasonal-isotope-epsilon-visualization": ("selected_season_labels", ("selected_season_observations",), "geom_marquee"),
}


def assert_label_contract(manifest):
    label_role, base_roles, function = FAMILIES[manifest["name"]]
    module = manifest["modules"]["visualization"]
    columns = module["column_roles"]
    required = module["input_contract"]["roles"][label_role]["required_columns"]
    if "group" not in required or "group" not in columns[label_role]:
        raise ValueError("label data lacks its inherited group role")
    expected_paths = [f"column_roles.{role}.group" for role in base_roles] + [f"column_roles.{label_role}.group", f"column_roles.{label_role}.label_text"]
    constraints = module["validation_parameters"].get("inherited_aesthetic_bindings", [])
    matches = [c for c in constraints if c.get("layer_data_role") == label_role and c.get("aesthetic") == "group"]
    if len(matches) != 1 or matches[0].get("same_column_required") is not True or matches[0].get("shared_binding_paths") != expected_paths:
        raise ValueError("shared base-group and label-group/text binding constraint is incomplete")
    questions = {item["path"] for item in module["author_input_needed"]}
    resolved = []
    for path in expected_paths:
        _, role, column = path.split(".")
        value = columns[role][column]
        if value is None and path not in questions:
            raise ValueError("an unresolved inherited binding lacks its author question")
        if value is not None:
            resolved.append(value)
    if len(set(resolved)) > 1:
        raise ValueError("resolved inherited grouping and label bindings disagree")
    layers = [step["parameters"] for step in module["steps"] if step["parameters"].get("function") == function and step["parameters"].get("arguments", {}).get("data_role") == label_role]
    if len(layers) != 1:
        raise ValueError("expected one separate-data label layer")
    arguments = layers[0]["arguments"]
    if "inherit.aes" in arguments or "group" in arguments["mapping"]:
        raise ValueError("source-absent label inheritance override was introduced")


class IsotopeLabelContractTests(unittest.TestCase):
    def setUp(self):
        self.manifests = [json.loads((MANIFESTS / f"{name}.json").read_text()) for name in FAMILIES]

    def test_authored_contracts_preserve_shared_group_binding(self):
        for manifest in self.manifests:
            with self.subTest(family=manifest["name"]):
                assert_label_contract(manifest)

    def test_missing_group_role_is_rejected(self):
        for manifest in self.manifests:
            role = FAMILIES[manifest["name"]][0]
            manifest["modules"]["visualization"]["input_contract"]["roles"][role]["required_columns"].remove("group")
            with self.assertRaisesRegex(ValueError, "inherited group role"):
                assert_label_contract(manifest)

    def test_missing_shared_binding_constraint_is_rejected(self):
        for manifest in self.manifests:
            manifest["modules"]["visualization"]["validation_parameters"].pop("inherited_aesthetic_bindings")
            with self.assertRaisesRegex(ValueError, "constraint is incomplete"):
                assert_label_contract(manifest)

    def test_source_absent_override_is_rejected(self):
        for manifest in self.manifests:
            label_role, _, function = FAMILIES[manifest["name"]]
            for step in manifest["modules"]["visualization"]["steps"]:
                parameters = step["parameters"]
                if parameters.get("function") == function and parameters.get("arguments", {}).get("data_role") == label_role:
                    parameters["arguments"]["inherit.aes"] = False
            with self.assertRaisesRegex(ValueError, "source-absent"):
                assert_label_contract(manifest)

    def test_conflicting_resolved_bindings_are_rejected(self):
        for manifest in self.manifests:
            label_role, base_roles, _ = FAMILIES[manifest["name"]]
            columns = manifest["modules"]["visualization"]["column_roles"]
            columns[base_roles[0]]["group"] = "group_id"
            columns[label_role]["group"] = "other_group"
            with self.assertRaisesRegex(ValueError, "bindings disagree"):
                assert_label_contract(manifest)

    def test_missing_inherited_binding_question_is_rejected(self):
        for manifest in self.manifests:
            role = FAMILIES[manifest["name"]][0]
            module = manifest["modules"]["visualization"]
            module["author_input_needed"] = [q for q in module["author_input_needed"] if q["path"] != f"column_roles.{role}.group"]
            with self.assertRaisesRegex(ValueError, "author question"):
                assert_label_contract(manifest)


if __name__ == "__main__":
    unittest.main()
