`timescale 1ns/1ps

module counter_tb;
    reg clk;
    reg rst_n;
    reg enable;
    wire [3:0] count;

    counter dut (
        .clk(clk),
        .rst_n(rst_n),
        .enable(enable),
        .count(count)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("counter_tb.vcd");
        $dumpvars(0, counter_tb);

        clk = 1'b0;
        rst_n = 1'b0;
        enable = 1'b0;

        repeat (2) @(posedge clk);
        rst_n = 1'b1;
        enable = 1'b1;

        repeat (5) @(posedge clk);
        enable = 1'b0;

        if (count == 4'd5) begin
            $display("PASS: counter increments when enabled");
            $finish;
        end

        $display("FAIL: expected count=5, got count=%0d", count);
        $fatal;
    end
endmodule

