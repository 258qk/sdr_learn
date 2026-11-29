`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// 模块名 : debounce_tb
// 用途   : 验证 debounce —— 输入抖动时 key_out 只变化一次
//
// 验收 :
//   - 抖动期间 key_out 不跟着抖
//   - 稳定按住/松开后 key_out 各翻转一次
//////////////////////////////////////////////////////////////////////////////////

module debounce_tb();
//父模块信号
    reg  clk     = 1'b0;
    reg  rst_n   = 1'b0;
    reg  key_in  = 1'b0;
    wire key_out;
  
    // ---------------------------------------------------------------
    // TODO 1：例化 debounce，并把 CNT_MAX 覆盖成小值（例如 5）
    // ---------------------------------------------------------------
      debounce #(.CNT_MAX(5)) dut(
        .clk    (clk),
        .rst_n  (rst_n),
        .key_in (key_in),
        .key_out(key_out)
    );
    
    always  #5 clk = ~clk;
    
    reg prev_key_out = 1'b0;
    integer i = 0;

    initial begin
        #20  rst_n = 1'b1;
        //模拟按键按下时的抖动
        #10 key_in = 1'b1;
        #10 key_in = 1'b0;
        #10 key_in = 1'b1;
        #10 key_in = 1'b0;
        #10 key_in = 1'b1;
        //稳定按住
        key_in = 1'b1 ; #100;
        //模拟松开抖动
        #10 key_in = 1'b0;
        #10 key_in = 1'b1;
        #10 key_in = 1'b0;
        #10 key_in = 1'b1;
        #10 key_in = 1'b0;
        //稳定松开
        key_in = 1'b0; #100;

       if (i == 2) $display("PASS: 翻转 %0d 次", i);
       else $display("ERROR: 期望 2 次，实际 %0d 次", i);
       
       $finish;


    end
    // --------------------------------------------------------------
    // TODO 4：自动检查
    //   统计 key_out 的翻转次数：一次完整按下+松开应恰好 2 次
    // ---------------------------------------------------------------
    always@(posedge clk) begin
         prev_key_out <= key_out;
        if(key_out != prev_key_out) begin
            i = i + 1;
            $display("key_out changed at t=%0d ns", $time);
        end
       
    end
    // ---------------------------------------------------------------
    // TODO 5：跑完 $finish
    // ---------------------------------------------------------------

endmodule
