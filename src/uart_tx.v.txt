
module uart_tx (
    input wire clk,
    input wire rst_n,
    input wire start,
    input wire [7:0] data_in,
    output reg tx,
    output reg busy
);

parameter CLKS_PER_BIT = 104;

// Internal registers
reg [7:0] data_reg;
reg [6:0] clk_count;
reg [3:0] bit_index;
reg [1:0] state;

// States
localparam IDLE  = 2'd0;
localparam START = 2'd1;
localparam DATA  = 2'd2;
localparam STOP  = 2'd3;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        tx <= 1'b1;
        busy <= 1'b0;
        state <= IDLE;
        clk_count <= 0;
        bit_index <= 0;
        data_reg <= 0;
    end
    else begin
        case (state)

            IDLE: begin
                tx <= 1'b1;
                busy <= 1'b0;
                clk_count <= 0;

                if (start) begin
                    data_reg <= data_in;
                    busy <= 1'b1;
                    state <= START;
                end
            end

            START: begin
                tx <= 1'b0;

                if (clk_count == CLKS_PER_BIT-1) begin
                    clk_count <= 0;
                    bit_index <= 0;
                    state <= DATA;
                end
                else
                    clk_count <= clk_count + 1'b1;
            end

            DATA: begin
                tx <= data_reg[bit_index];

                if (clk_count == CLKS_PER_BIT-1) begin
                    clk_count <= 0;

                    if (bit_index == 7)
                        state <= STOP;
                    else
                        bit_index <= bit_index + 1'b1;
                end
                else
                    clk_count <= clk_count + 1'b1;
            end

            STOP: begin
                tx <= 1'b1;

                if (clk_count == CLKS_PER_BIT-1) begin
                    clk_count <= 0;
                    state <= IDLE;
                end
                else
                    clk_count <= clk_count + 1'b1;
            end

        endcase
    end
end

endmodule
