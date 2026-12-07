
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, Timer


@cocotb.test()
async def test_uart(dut):

    # Generate 1 MHz clock
    clock = Clock(dut.clk, 1, unit="us")
    cocotb.start_soon(clock.start())

    # Initialize inputs
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    # Reset the circuit
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 5)

    # UART should be idle
    assert int(dut.uo_out.value) & 1 == 1

    # Transmit 0x55
    dut.ui_in.value = 0x55
    dut.uio_in.value = 1

    # Wait until start bit begins
    await FallingEdge(dut.uo_out[0])

    # Remove start request
    dut.uio_in.value = 0

    # Sample in the middle of the first data bit
    await Timer(156, unit="us")

    # 0x55 = 01010101
    # UART transmits LSB first
    expected_bits = [1, 0, 1, 0, 1, 0, 1, 0]

    for bit in expected_bits:
        tx = int(dut.uo_out.value) & 1
        assert tx == bit, (
            f"Expected TX={bit}, got {tx}"
        )
        await Timer(104, unit="us")

    # Check stop bit
    tx = int(dut.uo_out.value) & 1
    assert tx == 1, "Stop bit incorrect"

    # Wait for transmission to finish
    await ClockCycles(dut.clk, 110)

    busy = (int(dut.uo_out.value) >> 1) & 1
    assert busy == 0, "UART still busy"

    dut._log.info("UART transmission successful!")
