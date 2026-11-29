`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// 模块名 : debounce
// 功能   : 按键消抖（两级同步 + 稳定计数 + 输出电平）
//
// 规格 :
//   - key_in 是异步输入，先打两拍同步，避免亚稳态
//   - 同步后的电平必须稳定超过 CNT_MAX 个时钟，才更新 key_out
//   - 复位期间 key_out 清 0
//////////////////////////////////////////////////////////////////////////////////

module debounce #(
    parameter integer CNT_MAX = 2_000_000   // 100 MHz 下约 20 ms
)(
    input  wire clk,
    input  wire rst_n,
    input  wire key_in,    // 异步按键输入
    output reg  key_out    // 消抖后的电平
);

    // ---------------------------------------------------------------
    // TODO 1：两级同步器（key_in -> sync0 -> sync1）
    // ---------------------------------------------------------------
    reg sync0, sync1;
    always @(posedge clk) begin
        if(!rst_n)begin
            sync0 <= 0;
            sync1 <= 0;
        end
        else begin
            sync0 <= key_in;
            sync1 <= sync0;
        end
    end

    reg [24:0] cnt; // 25 位宽，足够计数到 2_000_000
    always @(posedge clk) begin
        if(!rst_n)begin
            cnt <= 0;
            key_out <= 0;
           
        end
        else if(sync1 == key_out) begin
            cnt <= 0;
        end
        else if(cnt == CNT_MAX) begin
            key_out <= sync1;
            cnt <= 0;
        end
        else begin
            cnt <= cnt + 1;
        end
    end
    // ---------------------------------------------------------------
endmodule
