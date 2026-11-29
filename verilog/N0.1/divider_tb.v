`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// 模块名 : divider_tb
// 用途   : 验证 divider —— led 是否每 5 个时钟周期翻转一次
//
// 时钟   : 周期 10 ns（等效 100 MHz）
// 复位   : 0 ~ 22 ns 为低（复位有效），22 ns 释放
// 时长   : 观察 30 个上升沿
//////////////////////////////////////////////////////////////////////////////////

module divider_tb();

    reg  clk   = 1'b0;
    reg  rst_n = 1'b0;
    wire led;

    // ---------- 例化待测模块 ----------
    divider dut(
        .clk  (clk),
        .rst_n(rst_n),
        .led  (led)
    );

    // ---------- 时钟：每 5 ns 翻转一次 → 周期 10 ns ----------
    always #5 clk = ~clk;

    // ---------- 激励 ----------
    reg prev_led = 1'b0;
    reg [2:0] prev_cnt = 3'b0;
    integer  n_toggle = 0;
    integer i;

    initial begin
        // 22 ns 释放复位：故意错开 25 ns 的时钟沿，避免竞争
        #22 rst_n = 1'b1;

        for (i = 0; i < 30; i = i + 1) begin
            @(posedge clk);     // 等下一个上升沿
            #1;                 // 等 1 ns，让非阻塞赋值落定后再采样

            //---------------------------------------------------------
            // 自动检查：led 发生翻转时，当前 cnt 必须为 4
            //---------------------------------------------------------
            if(led != prev_led) begin
                n_toggle = n_toggle + 1;
                if(prev_cnt != 4) begin
                    $display("ERROR: led changed at cnt=%0d", dut.cnt);
                end
            end
             prev_led = led; // 记住当前的 led
             prev_cnt = dut.cnt; // 记住当前的 cnt
            // $time 的单位 = timescale 里的 1ns，所以直接 %0d 就是 ns
            $display("t=%0d ns   cnt=%0d   led=%b", $time, dut.cnt, led);
        end

        // ---------- 检查器小结 ----------
        // 规则：led 发生翻转时，翻转前一拍的 cnt 必须是 4（第 5 拍翻转）
        // 注意：prev_cnt 必须声明为 [2:0]，否则会静默截断（见 problems.md P002）
        // 验证方法：故障注入（把 DUT 的 cnt==4 改成 cnt==3）应报 ERROR
        $finish;
    end

endmodule
