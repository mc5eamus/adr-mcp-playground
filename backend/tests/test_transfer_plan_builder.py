import pytest

from app.services.transfer_plan_builder import (
    TransferPlanBuildError,
    build_transfer_plan,
)


class TestExplicitMode:
    def test_single_well_pair(self):
        steps = build_transfer_plan(
            [{"source_well": "A01", "target_well": "A01", "volume_ul": 50.0}]
        )
        assert len(steps) == 1
        assert steps[0].source_well == "A01"
        assert steps[0].target_well == "A01"
        assert steps[0].requested_volume_ul == 50.0
        assert steps[0].step_number == 1

    def test_multiple_explicit_steps(self):
        defs = [
            {"source_well": "A01", "target_well": "B01", "volume_ul": 25.0},
            {"source_well": "A02", "target_well": "B02", "volume_ul": 50.0},
            {"source_well": "A03", "target_well": "B03", "volume_ul": 75.0},
        ]
        steps = build_transfer_plan(defs)
        assert len(steps) == 3
        assert steps[0].step_number == 1
        assert steps[1].step_number == 2
        assert steps[2].step_number == 3

    def test_missing_source_well_raises(self):
        with pytest.raises(TransferPlanBuildError, match="source_well"):
            build_transfer_plan(
                [{"target_well": "A01", "volume_ul": 50.0}]
            )

    def test_missing_target_well_raises(self):
        with pytest.raises(TransferPlanBuildError, match="target_well"):
            build_transfer_plan(
                [{"source_well": "A01", "volume_ul": 50.0}]
            )

    def test_invalid_source_well_raises(self):
        with pytest.raises(TransferPlanBuildError, match="source well 'Z99'"):
            build_transfer_plan(
                [{"source_well": "Z99", "target_well": "A01", "volume_ul": 50.0}]
            )

    def test_invalid_target_well_raises(self):
        with pytest.raises(TransferPlanBuildError, match="target well 'I01'"):
            build_transfer_plan(
                [{"source_well": "A01", "target_well": "I01", "volume_ul": 50.0}],
                target_plate_format="96",
            )

    def test_zero_volume_raises(self):
        with pytest.raises(TransferPlanBuildError, match="volume_ul"):
            build_transfer_plan(
                [{"source_well": "A01", "target_well": "B01", "volume_ul": 0}]
            )

    def test_missing_volume_raises(self):
        with pytest.raises(TransferPlanBuildError, match="volume_ul"):
            build_transfer_plan(
                [{"source_well": "A01", "target_well": "B01"}]
            )


class TestFullPlateMode:
    def test_96_well_full_plate(self):
        steps = build_transfer_plan(
            [{"transfer_mode": "full_plate", "volume_ul": 100.0}],
            source_plate_format="96",
            target_plate_format="96",
        )
        assert len(steps) == 96
        assert steps[0].source_well == "A01"
        assert steps[0].target_well == "A01"
        assert steps[-1].source_well == "H12"
        assert steps[-1].target_well == "H12"

    def test_384_well_full_plate(self):
        steps = build_transfer_plan(
            [{"transfer_mode": "full_plate", "volume_ul": 50.0}],
            source_plate_format="384",
            target_plate_format="384",
        )
        assert len(steps) == 384

    def test_mismatched_formats_raises(self):
        with pytest.raises(TransferPlanBuildError, match="matching formats"):
            build_transfer_plan(
                [{"transfer_mode": "full_plate", "volume_ul": 50.0}],
                source_plate_format="96",
                target_plate_format="384",
            )


class TestWellListMode:
    def test_well_list_pairs(self):
        steps = build_transfer_plan(
            [
                {
                    "transfer_mode": "well_list",
                    "source_wells": ["A01", "A02", "A03"],
                    "target_wells": ["B01", "B02", "B03"],
                    "volume_ul": 30.0,
                }
            ]
        )
        assert len(steps) == 3
        assert steps[0].source_well == "A01"
        assert steps[0].target_well == "B01"

    def test_mismatched_list_lengths_raises(self):
        with pytest.raises(TransferPlanBuildError, match="same length"):
            build_transfer_plan(
                [
                    {
                        "transfer_mode": "well_list",
                        "source_wells": ["A01", "A02"],
                        "target_wells": ["B01"],
                        "volume_ul": 30.0,
                    }
                ]
            )

    def test_empty_well_lists_raises(self):
        with pytest.raises(TransferPlanBuildError, match="cannot be empty"):
            build_transfer_plan(
                [
                    {
                        "transfer_mode": "well_list",
                        "source_wells": [],
                        "target_wells": [],
                        "volume_ul": 30.0,
                    }
                ]
            )

    def test_invalid_well_in_list_raises(self):
        with pytest.raises(TransferPlanBuildError, match="invalid"):
            build_transfer_plan(
                [
                    {
                        "transfer_mode": "well_list",
                        "source_wells": ["A01", "Z99"],
                        "target_wells": ["B01", "B02"],
                        "volume_ul": 30.0,
                    }
                ]
            )


class TestStepProperties:
    def test_custom_properties_forwarded(self):
        steps = build_transfer_plan(
            [
                {
                    "source_well": "A01",
                    "target_well": "B01",
                    "volume_ul": 100.0,
                    "liquid_type": "viscous",
                    "aspirate_speed": 5.0,
                    "dispense_speed": 10.0,
                    "mix_before": True,
                    "mix_after": True,
                    "tip_strategy": "reuse_tip",
                }
            ]
        )
        s = steps[0]
        assert s.liquid_type == "viscous"
        assert s.aspirate_speed == 5.0
        assert s.dispense_speed == 10.0
        assert s.mix_before is True
        assert s.mix_after is True
        assert s.tip_strategy == "reuse_tip"

    def test_defaults_applied(self):
        steps = build_transfer_plan(
            [{"source_well": "A01", "target_well": "B01", "volume_ul": 50.0}]
        )
        s = steps[0]
        assert s.liquid_type == "aqueous"
        assert s.mix_before is False
        assert s.tip_strategy == "new_tip"

    def test_step_numbering_across_definitions(self):
        """Multiple step defs with well_list should number continuously."""
        steps = build_transfer_plan(
            [
                {
                    "transfer_mode": "well_list",
                    "source_wells": ["A01", "A02"],
                    "target_wells": ["B01", "B02"],
                    "volume_ul": 10.0,
                },
                {
                    "source_well": "C01",
                    "target_well": "D01",
                    "volume_ul": 20.0,
                },
            ]
        )
        assert len(steps) == 3
        assert [s.step_number for s in steps] == [1, 2, 3]
