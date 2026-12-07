
module tt_um_uart_tx (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

wire tx;
wire busy;

// Instantiate our UART transmitter
uart_tx #(
    .CLKS_PER_BIT(104)
) uart_inst (
    .clk(clk),
    .rst_n(rst_n),
    .start(uio_in[0]),
    .data_in(ui_in),
    .tx(tx),
    .busy(busy)
);

// Connect UART outputs to Tiny Tapeout pins
assign uo_out = {6'b000000, busy, tx};

// Bidirectional pins are configured as inputs
assign uio_out = 8'b00000000;
assign uio_oe  = 8'b00000000;

// ena is unused in this initial design

endmodule
