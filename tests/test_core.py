import unittest

from mini_port_range_expander import expand_ports


class ExpandPortsTests(unittest.TestCase):
    def test_single_port(self):
        self.assertEqual(expand_ports("80"), {80})

    def test_comma_separated_ports(self):
        self.assertEqual(expand_ports("80,443"), {80, 443})

    def test_simple_range_is_inclusive(self):
        self.assertEqual(expand_ports("8000-8003"), {8000, 8001, 8002, 8003})

    def test_mixed_items(self):
        self.assertEqual(
            expand_ports("80,443,8000-8002"),
            {80, 443, 8000, 8001, 8002},
        )

    def test_duplicates_are_collapsed(self):
        self.assertEqual(expand_ports("80,80,80-82"), {80, 81, 82})

    def test_whitespace_is_ignored(self):
        self.assertEqual(expand_ports(" 80 , 443 , 8000 - 8002 "), {80, 443, 8000, 8001, 8002})

    def test_reversed_range_is_normalised(self):
        self.assertEqual(expand_ports("8003-8000"), {8000, 8001, 8002, 8003})

    def test_single_port_range(self):
        self.assertEqual(expand_ports("80-80"), {80})

    def test_full_range_boundaries(self):
        self.assertEqual(expand_ports("1,65535"), {1, 65535})

    def test_empty_spec_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("")

    def test_trailing_comma_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("80,")

    def test_leading_comma_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports(",80")

    def test_double_comma_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("80,,443")

    def test_non_numeric_port_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("http")

    def test_signed_port_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("+80")

    def test_port_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("0")

    def test_port_above_max_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("65536")

    def test_range_with_too_many_dashes_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("80-90-100")

    def test_range_with_empty_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            expand_ports("80-")

    def test_non_string_spec_is_rejected(self):
        with self.assertRaises(TypeError):
            expand_ports(80)  # type: ignore[arg-type]

    def test_result_is_a_set_of_ints(self):
        result = expand_ports("80")
        self.assertIsInstance(result, set)
        self.assertTrue(all(isinstance(p, int) for p in result))


if __name__ == "__main__":
    unittest.main()
