import unittest
import pandas as pd
from task_b90_formula_checks import ART, OUT
from task_b92_make_v4_numbers import SELECTORS, DRAFT, render_macros, render_main_table, select_value


class MacroSelectorTests(unittest.TestCase):
    def test_wrong_csv_value_changes_every_selected_macro(self):
        tables = {name: pd.read_csv(OUT/name) for name in {s[1] for s in SELECTORS}}
        original, _ = render_macros(tables)
        for macro, file, selector, column, _, _ in SELECTORS:
            mutated = {name: frame.copy(deep=True) for name, frame in tables.items()}
            mask = pd.Series(True, index=mutated[file].index)
            for key, value in selector.items():
                mask &= mutated[file][key].eq(value)
            mutated[file].loc[mask, column] += .123
            changed, _ = render_macros(mutated)
            self.assertNotEqual(original, changed, macro)
            old_line = next(x for x in original.splitlines() if "{"+"\\"+macro+"}" in x)
            new_line = next(x for x in changed.splitlines() if "{"+"\\"+macro+"}" in x)
            self.assertNotEqual(old_line, new_line)

    def test_nonunique_selector_rejected(self):
        with self.assertRaises(ValueError):
            select_value(pd.DataFrame({"key": ["a", "a"], "value": [1, 2]}), {"key": "a"}, "value")

    def test_generated_macros_and_manifest(self):
        tables = {name: pd.read_csv(OUT/name) for name in {s[1] for s in SELECTORS}}
        macros, manifest = render_macros(tables)
        self.assertEqual(macros, (DRAFT/"numbers_v4.tex").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest), len(SELECTORS))
        self.assertEqual(manifest.to_csv(index=False).splitlines(),
                         (OUT/"macro_manifest.csv").read_text(encoding="utf-8").splitlines())

    def test_table_changes_with_model_and_random_csv_mutations(self):
        metrics = pd.read_csv(ART/"standard_ab_v2/e2_seed_metrics.csv")
        random = pd.read_csv(OUT/"random_summary.csv")
        original = render_main_table(metrics, random)
        self.assertEqual(original, (DRAFT/"tables_v4/tab_main.tex").read_text(encoding="utf-8"))
        changed = metrics.copy()
        ix = changed[(changed.model == "CatBoost") & (changed.budget == "A") &
                     (changed.target == "y1") & (changed.snapshot == "latest")].index[0]
        changed.loc[ix, "p10"] += .1
        self.assertNotEqual(original, render_main_table(changed, random))
        changed_random = random.copy()
        changed_random.loc[changed_random.metric == "precision", "expectation"] += .1
        self.assertNotEqual(original, render_main_table(metrics, changed_random))


if __name__ == "__main__":
    unittest.main()
