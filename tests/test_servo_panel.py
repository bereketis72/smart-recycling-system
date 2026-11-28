import unittest
import tempfile
import io
import json
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

from scripts.servo_panel import ServoControl, BIN_TARGETS, LID_CYCLES, LID_ANGLES_CAPS, LID_STEPS_CAPS, PULSE_CAPS, Handler


class FakeSerial:
    def __init__(self):
        self.commands = []
        self.reply = b''
        self.fail_command = None
        self.open_count = 0
        self.close_count = 0

    def open(self):
        self.open_count += 1

    def close(self):
        self.close_count += 1

    def reset_input_buffer(self):
        self.reply = b''

    def write(self, data):
        command = data.decode().strip()
        self.commands.append(command)
        if command == 'PULSE_CAPS':
            self.reply = (PULSE_CAPS + '\n').encode()
            return
        if command == 'CAPS':
            self.reply = b'BTU_SERVO_CAPS lid_presets=1 close_us=1000 open_us=2000\n'
            if command == self.fail_command:
                self.reply = b'WRONG_FIRMWARE\n'
            return
        if command == 'LID_STEPS':
            self.reply = (LID_STEPS_CAPS + '\n').encode()
            return
        if command == 'LID_ANGLES':
            self.reply = (LID_ANGLES_CAPS + '\n').encode()
            return
        if command == 'BIN_CAPS':
            self.reply = b'BTU_SERVO_BINS positions=5 nominal_step_deg=16 pulses_us=1144,1322,1500,1678,1856\n'
            return
        pulses = {'STATUS': 0, 'STOP': 0, 'ARM': 1500, 'LEFT': 1400, 'CENTER': 1500,
                  'RIGHT': 1600, 'CLOSE': 1000, 'OPEN': 2000}
        pulses.update({command: pulse for command, pulse in BIN_TARGETS.values()})
        pulses.update(dict(LID_CYCLES.values()))
        pulse = int(command[1:]) if command.startswith('P') else pulses[command]
        self.reply = (f'BTU_SERVO_TEST pin=26 armed={int(pulse != 0)} pulse_us={pulse} timeout_ms=5000\n').encode()
        if command == self.fail_command:
            self.reply = b'WRONG_FIRMWARE\n'

    def readline(self):
        reply, self.reply = self.reply, b''
        return reply


class ServoPanelTests(unittest.TestCase):
    def test_startup_does_not_arm(self):
        wire = FakeSerial()
        ServoControl(wire)
        self.assertEqual(wire.commands, ['STATUS'])

    def test_invalid_action_never_writes(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        with self.assertRaises(ValueError):
            control.act('180')
        self.assertEqual(wire.commands, ['STATUS'])

    def test_movement_always_stops(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.cancel.wait = lambda _: True
        control.act('left')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'ARM', 'LEFT', 'STOP'])

    def test_stop_does_not_arm(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.act('stop')
        self.assertEqual(wire.commands, ['STATUS', 'STOP'])

    def test_wrong_movement_reply_still_stops(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        wire.fail_command = 'LEFT'
        with self.assertRaises(RuntimeError):
            control.act('left')
        self.assertEqual(wire.commands[-1], 'STOP')

    def test_wrong_startup_firmware_never_arms(self):
        wire = FakeSerial()
        wire.fail_command = 'STATUS'
        with self.assertRaises(RuntimeError):
            ServoControl(wire)
        self.assertEqual(wire.commands, ['STATUS', 'STATUS'])

    def test_fragmented_serial_reply_is_reassembled(self):
        wire = FakeSerial()
        original_read = wire.readline
        fragments = []

        def read_fragment():
            if fragments:
                return fragments.pop(0)
            whole = original_read()
            if whole:
                fragments.append(whole[12:])
                return whole[:12]
            return b''

        wire.readline = read_fragment
        ServoControl(wire)
        self.assertEqual(wire.commands, ['STATUS'])

    def test_dropped_status_is_retried_without_motion(self):
        wire = FakeSerial()
        original_write = wire.write
        def drop_first(data):
            original_write(data)
            if len(wire.commands) == 1:
                wire.reply = b''
        wire.write = drop_first
        ServoControl(wire)
        self.assertEqual(wire.commands, ['STATUS', 'STATUS'])

    def test_missing_movement_reply_is_not_replayed(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        wire.fail_command = 'RIGHT'
        with self.assertRaisesRegex(RuntimeError, 'RIGHT'):
            control.act('right')
        self.assertEqual(wire.commands.count('RIGHT'), 1)
        self.assertEqual(wire.commands[-1], 'STOP')

    def test_stop_reply_loss_is_retried_without_arm(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        original_write = wire.write
        def drop_first_stop(data):
            original_write(data)
            if wire.commands.count('STOP') == 1:
                wire.reply = b''
        wire.write = drop_first_stop
        control.act('stop')
        self.assertEqual(wire.commands, ['STATUS', 'STOP', 'STOP'])

    def test_lid_references_do_not_move_via_center(self):
        for action, command in [('close', 'CLOSE'), ('open', 'P1250')]:
            with self.subTest(action=action):
                wire = FakeSerial()
                control = ServoControl(wire)
                control.cancel.wait = lambda _: True
                control.act(action)
                self.assertEqual(wire.commands, ['STATUS', 'STATUS', command, 'STOP'])

    def test_unacknowledged_lid_open_is_not_replayed(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        wire.fail_command = 'P1250'
        with self.assertRaisesRegex(RuntimeError, 'P1250'):
            control.act('open')
        self.assertEqual(wire.commands.count('P1250'), 1)
        self.assertEqual(wire.commands[-1], 'STOP')

    def test_preset_capability_is_checked_without_motion(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.exchange('CAPS', armed=False,
                         expected='BTU_SERVO_CAPS lid_presets=1 close_us=1000 open_us=2000')
        self.assertEqual(wire.commands, ['STATUS', 'CAPS'])

    def test_missing_preset_capability_fails_without_motion(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        wire.fail_command = 'CAPS'
        with self.assertRaises(RuntimeError):
            control.exchange('CAPS', armed=False,
                             expected='BTU_SERVO_CAPS lid_presets=1 close_us=1000 open_us=2000')
        self.assertEqual(wire.commands, ['STATUS', 'CAPS'])

    def test_stale_handle_before_movement_reopens_and_verifies(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.cancel.wait = lambda _: True
        original_write = wire.write
        failed = False
        def lose_first_status(data):
            nonlocal failed
            if data == b'STATUS\n' and not failed:
                failed = True
                raise OSError('device handle invalid')
            original_write(data)
        wire.write = lose_first_status
        with patch('scripts.servo_panel.time.sleep'):
            control.act('close')
        self.assertEqual(wire.open_count, 1)
        self.assertEqual(wire.close_count, 1)
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'STOP', 'CLOSE', 'STOP'])

    def test_transport_failure_during_move_never_replays_move(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        original_write = wire.write
        def lose_open(data):
            original_write(data)
            if data == b'P1250\n':
                raise OSError('device disappeared after write')
        wire.write = lose_open
        with self.assertRaises(OSError):
            control.act('open')
        self.assertEqual(wire.commands.count('P1250'), 1)
        self.assertEqual(wire.commands[-1], 'STOP')
        self.assertEqual(wire.open_count, 0)

    def test_stop_reconnects_without_movement(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        original_write = wire.write
        failed = False
        def lose_stop(data):
            nonlocal failed
            if data == b'STOP\n' and not failed:
                failed = True
                raise OSError('invalid handle')
            original_write(data)
        wire.write = lose_stop
        with patch('scripts.servo_panel.time.sleep'):
            control.act('stop')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'STOP'])
        self.assertEqual(wire.open_count, 1)

    def test_wrong_identity_after_reconnect_never_moves(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        original_write = wire.write
        failed = False
        def stale_then_wrong_device(data):
            nonlocal failed
            if data == b'STATUS\n' and not failed:
                failed = True
                raise OSError('invalid handle')
            original_write(data)
            if data == b'STATUS\n':
                wire.reply = b'ANOTHER_DEVICE\n'
        wire.write = stale_then_wrong_device
        with patch('scripts.servo_panel.time.sleep'):
            with self.assertRaises(RuntimeError):
                control.act('close')
        self.assertNotIn('CLOSE', wire.commands)
        self.assertNotIn('ARM', wire.commands)

    def test_five_bin_targets_are_symmetric_and_go_directly(self):
        pulses = [pulse for _, pulse in BIN_TARGETS.values()]
        self.assertEqual(pulses[2], 1500)
        self.assertEqual([b-a for a,b in zip(pulses,pulses[1:])], [178]*4)
        self.assertEqual(pulses[0]+pulses[4], 3000)
        for action, (command, _) in BIN_TARGETS.items():
            with self.subTest(action=action):
                wire = FakeSerial()
                control = ServoControl(wire)
                control.cancel.wait = lambda _: True
                control.act(action)
                self.assertEqual(wire.commands, ['STATUS', 'STATUS', command, 'STOP'])

    def test_nonexistent_bin_cannot_move(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        with self.assertRaises(ValueError):
            control.act('bin6')
        self.assertEqual(wire.commands, ['STATUS'])

    def test_lid_cycles_open_then_return_without_initial_move(self):
        for action, (command, pulse) in LID_CYCLES.items():
            with self.subTest(action=action):
                wire = FakeSerial()
                control = ServoControl(wire)
                waits = []
                control.cancel.wait = lambda seconds: waits.append(seconds)
                control.act(action)
                self.assertEqual(wire.commands, ['STATUS', 'STATUS', command, 'P1000', 'STOP'])
                self.assertEqual(waits, [1.5, 3.5])
                self.assertEqual(control.phase, 'complete')
                self.assertNotIn('ARM', wire.commands)
                self.assertIn(pulse, (1056, 1111, 1167, 1222, 1250, 1500))

    def test_cancel_after_open_never_closes_automatically(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        waits = []
        def wait(seconds):
            waits.append(seconds)
            if len(waits) == 1:
                control.cancel.set()
        control.cancel.wait = wait
        control.act('cycle30')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1167', 'STOP'])

    def test_failed_open_cycle_stops_without_return_motion_or_retry(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.cancel.wait = lambda seconds: None
        wire.fail_command = 'P1167'
        with self.assertRaises(RuntimeError):
            control.act('cycle30')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1167', 'STOP'])

    def test_failed_return_stops_without_retry(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.cancel.wait = lambda seconds: None
        wire.fail_command = 'P1000'
        with self.assertRaises(RuntimeError):
            control.act('cycle45')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1250', 'P1000', 'STOP'])
        self.assertEqual(control.phase, 'error')

    def test_phase_follows_open_wait_and_reverse_return(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        phases = []
        control.cancel.wait = lambda seconds: phases.append(control.phase)
        control.act('cycle45')
        self.assertEqual(phases, ['waiting', 'returning'])
        self.assertEqual(control.phase, 'complete')

    def test_cancel_during_extended_return_stops_without_more_moves(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        def wait(seconds):
            if control.phase == 'returning':
                self.assertEqual(seconds, 3.5)
                control.cancel.set()
        control.cancel.wait = wait
        control.act('cycle45')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1250', 'P1000', 'STOP'])
        self.assertEqual(control.phase, 'stopped')

    def test_lid_angle_capabilities_are_passive(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.exchange('LID_ANGLES', armed=False, expected=LID_ANGLES_CAPS)
        self.assertEqual(wire.commands, ['STATUS', 'LID_ANGLES'])

    def test_small_steps_are_distinct_and_capability_is_passive(self):
        self.assertEqual([LID_CYCLES[f'cycle{n}'][1] for n in (10, 20, 30, 40)],
                         [1056, 1111, 1167, 1222])
        wire = FakeSerial()
        control = ServoControl(wire)
        control.exchange('LID_STEPS', armed=False, expected=LID_STEPS_CAPS)
        self.assertEqual(wire.commands, ['STATUS', 'LID_STEPS'])

    def test_trim_is_single_small_target_without_arm_and_stops(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        waits = []
        control.cancel.wait = lambda seconds: waits.append(seconds)
        control.act('trim_close')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P975', 'STOP'])
        self.assertEqual(waits, [0.35])
        self.assertEqual(control.trim_us, 975)
        self.assertTrue(control.trim_valid)
        control.act('trim_open')
        self.assertEqual(wire.commands[-3:], ['STATUS', 'P1000', 'STOP'])

    def test_trim_capability_and_limit_fail_without_motion(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        with self.assertRaises(ValueError):
            control.act('trim_close')
        control.pulse_targets = True
        control.trim_us = 500
        with self.assertRaises(ValueError):
            control.act('trim_close')
        self.assertEqual(wire.commands, ['STATUS'])

    def test_failed_trim_cannot_be_saved_and_never_replays(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        wire.fail_command = 'P975'
        with self.assertRaises(RuntimeError):
            control.act('trim_close')
        with self.assertRaises(ValueError):
            control.act('save_closed')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P975', 'STOP'])

    def test_confirmed_close_is_persisted_without_movement_and_used_by_cycle(self):
        with tempfile.TemporaryDirectory() as folder:
            profile = Path(folder) / 'lid.json'
            wire = FakeSerial()
            control = ServoControl(wire, profile)
            control.pulse_targets = True
            control.cancel.wait = lambda seconds: None
            control.act('trim_close')
            before = list(wire.commands)
            control.act('save_closed')
            self.assertEqual(wire.commands, before)
            reopened = ServoControl(FakeSerial(), profile)
            self.assertEqual(reopened.close_us, 975)
            self.assertTrue(reopened.calibrated)
            control.act('cycle45')
            self.assertEqual(wire.commands[-4:], ['STATUS', 'P1225', 'P975', 'STOP'])
            self.assertFalse(control.trim_valid)

    def test_shifted_cycle_out_of_range_never_moves(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        control.calibrated = True
        control.close_us = 1600
        with self.assertRaises(ValueError):
            control.act('cycle90')
        self.assertEqual(wire.commands, ['STATUS'])

    def test_corrupt_calibration_fails_before_serial_command(self):
        with tempfile.TemporaryDirectory() as folder:
            profile = Path(folder) / 'lid.json'
            profile.write_text('{"close_us": 0}')
            wire = FakeSerial()
            with self.assertRaises(ValueError):
                ServoControl(wire, profile)
            self.assertEqual(wire.commands, [])

    def test_http_stop_remains_available_if_saved_profile_lacks_firmware_support(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.calibrated = True
        handler = Handler.__new__(Handler)
        body = json.dumps({'action': 'stop'}).encode()
        handler.path = '/move'
        handler.headers = {'Content-Length': str(len(body))}
        handler.rfile = io.BytesIO(body)
        handler.server = SimpleNamespace(server_port=8892, control=control, lid_cycles=True,
                                         lid_small_steps=True, lid_presets=True, bin_presets=True)
        replies = []
        handler.respond = lambda code, data: replies.append((code, data))
        handler.do_POST()
        self.assertEqual(replies[0][0], 200)
        self.assertEqual(wire.commands, ['STATUS', 'STOP'])
        body = json.dumps({'action': 'trim_close'}).encode()
        handler.headers['Content-Length'] = str(len(body))
        handler.rfile = io.BytesIO(body)
        handler.do_POST()
        self.assertEqual(replies[-1][0], 409)
        self.assertEqual(wire.commands, ['STATUS', 'STOP'])

    def test_fresh_setup_rejects_moves_but_stop_works(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.setup_reset = True
        handler = Handler.__new__(Handler)
        handler.path = '/move'
        handler.server = SimpleNamespace(control=control, server_port=8892)
        replies = []
        handler.respond = lambda code, data: replies.append((code, data))
        for action in ('trim_close', 'cycle45', 'bin1', 'left', 'save_closed', 'stop'):
            body = json.dumps({'action': action}).encode()
            handler.headers = {'Content-Length': str(len(body))}
            handler.rfile = io.BytesIO(body)
            handler.do_POST()
            self.assertEqual(replies[-1][0], 200 if action == 'stop' else 409)
        self.assertEqual(wire.commands, ['STATUS', 'STOP'])

    def test_supported_center_probe_sends_one_target_and_stop(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        waits = []
        control.cancel.wait = lambda seconds: waits.append(seconds)
        control.act('probe_center')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1500', 'STOP'])
        self.assertEqual(waits, [0.2])
        self.assertFalse(control.calibrated)
        self.assertFalse(control.trim_valid)

    def test_failed_probe_stops_without_replay(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        wire.fail_command = 'P1500'
        with self.assertRaises(RuntimeError):
            control.act('probe_center')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1500', 'STOP'])

    def test_probe_needs_verified_target_capability(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        with self.assertRaises(ValueError):
            control.act('probe_center')
        self.assertEqual(wire.commands, ['STATUS'])

    def test_probe_is_available_during_passive_setup_without_unlocking_cycles(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.setup_reset = True
        control.pulse_targets = True
        control.cancel.wait = lambda seconds: None
        handler = Handler.__new__(Handler)
        handler.path = '/move'
        handler.server = SimpleNamespace(control=control, server_port=8892)
        replies = []
        handler.respond = lambda code, data: replies.append((code, data))
        for action in ('probe_center', 'cycle45'):
            body = json.dumps({'action': action}).encode()
            handler.headers = {'Content-Length': str(len(body))}
            handler.rfile = io.BytesIO(body)
            handler.do_POST()
            self.assertEqual(replies[-1][0], 200 if action == 'probe_center' else 409)
        self.assertTrue(control.setup_reset)
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1500', 'STOP'])

    def test_upper_probe_uses_one_distinct_target_then_stop(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        control.cancel.wait = lambda seconds: self.assertEqual(seconds, 0.2)
        control.act('probe_upper')
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1600', 'STOP'])
        self.assertFalse(control.calibrated)

    def test_lower_probe_uses_decreasing_target_then_stop(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.pulse_targets = True
        control.cancel.wait = lambda seconds: self.assertEqual(seconds, 0.2)
        control.act('probe_upper')
        control.act('probe_lower')
        self.assertEqual(wire.commands[-3:], ['STATUS', 'P1400', 'STOP'])
        self.assertFalse(control.trim_valid)

    def test_isolated_ten_degree_mode_keeps_other_moves_blocked(self):
        wire = FakeSerial()
        control = ServoControl(wire)
        control.setup_reset = True
        control.allow_lid10_test = True
        control.pulse_targets = True
        control.cancel.wait = lambda seconds: None
        handler = Handler.__new__(Handler)
        handler.path = '/move'
        handler.server = SimpleNamespace(control=control, server_port=8892, lid_cycles=True,
                                         lid_small_steps=True, lid_presets=True, bin_presets=True)
        replies = []
        handler.respond = lambda code, data: replies.append((code, data))
        for action in ('cycle10', 'cycle20', 'cycle45', 'bin1', 'left', 'save_closed', 'stop'):
            body = json.dumps({'action': action}).encode()
            handler.headers = {'Content-Length': str(len(body))}
            handler.rfile = io.BytesIO(body)
            handler.do_POST()
            self.assertEqual(replies[-1][0], 200 if action in ('cycle10', 'stop') else 409)
        self.assertEqual(wire.commands, ['STATUS', 'STATUS', 'P1056', 'P1000', 'STOP', 'STOP'])
        self.assertFalse(control.calibrated)
