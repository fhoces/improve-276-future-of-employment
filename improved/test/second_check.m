% Diagnostics of the second check (22 December 2026), made AFTER the main number was known. None of them is a result of this work.
% usage: octave-cli --norc second_check.m <gpml folder> <folder improved/>
% It uses the functions of code/04_classifier.m. Output: out/second_check_probabilities.csv, and Table 2 lines on the screen.
args = argv(); R = args{2}; src = fileread(fullfile(R, 'code', '04_classifier.m'));
a = strfind(src, 'function [soc, X]'); b = strfind(src, '[soc, X] = read_features(ffile)'); eval(src(a(1):b(1) - 1));
here = pwd; cd(args{1}); startup; cd(here); warning('off', 'all'); more off;
out = fullfile(R, 'out'); af = fullfile(out, 'appendix_a.csv'); ells = [10 30 100 300]; sfs = [1 5]; K = [3 4 9];
[soc, G] = read_features(fullfile(out, 'features_levels_as_given.csv')); [~, X] = read_features(fullfile(out, 'features.csv'));
y = read_labels(af, soc); L = y ~= 0; ard = {@covSEard};
h = fit(G(L, :), y(L), ard, grid2(ells, sfs, 9), 200); p1 = prob(h, ard, G(L, :), y(L), G);
h = fit(X(L, K), y(L), ard, grid2(ells, sfs, 3), 200); p2 = prob(h, ard, X(L, K), y(L), X(:, K));
f = fopen(fullfile(out, 'second_check_probabilities.csv'), 'w'); fprintf(f, 'soc,levels_as_given,three_variables\n');
for i = 1:numel(p1), fprintf(f, '%s,%.8f,%.8f\n', soc{i}, p1(i), p2(i)); end; fclose(f);
% Table 2 with one and with nine length scales, on another draw of 100 halves (seed 277, drawn first: the toolbox's inference
% also takes random numbers). The standard error is over the 100 halves.
Z = X(L, :); t = y(L); n = numel(t); rand('twister', 277); H = zeros(100, n); for r = 1:100, H(r, :) = randperm(n); end
spec = {'one length scale', {@covSEiso}, log([30 1]); 'one length scale per variable', ard, [log(30) * ones(1, 9) 0]}; r2 = nan(100, 2, 2);
for r = 1:100, for k = 1:2
  tr = H(r, 1:n/2); te = H(r, n/2+1:end); h = fit(Z(tr, :), t(tr), spec{k, 2}, spec{k, 3}, 60); if isempty(h), continue; end
  p = prob(h, spec{k, 2}, Z(tr, :), t(tr), Z(te, :));
  r2(r, :, k) = [auc(p, t(te)), sum(log(p(t(te) > 0))) + sum(log(1 - p(t(te) < 0)))];
end, end
for k = 1:2
  ok = ~isnan(r2(:, 1, k)); m = mean(r2(ok, :, k), 1);
  printf('Table 2, %s: AUC %.4f (standard error %.4f), log-likelihood per half %.2f, halves run %d\n', spec{k, 1}, m(1), std(r2(ok, 1, k)) / sqrt(sum(ok)), m(2), sum(ok));
end
