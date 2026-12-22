% Gaussian process classifier of section 4.2 of the article, with the GPML toolbox (version 3.2).
% usage: octave-cli --norc 04_classifier.m <gpml folder> <features.csv> <appendix_a.csv> <out folder> <predict|table2>
%
% Zero mean, logistic likelihood, Expectation Propagation: article, page 264.
% Not stated there: the hyperparameters. Here they minimise the negative log marginal likelihood (GPML's minimize).
% A run is made from each starting value below and the lowest one is kept.
args = argv(); gpml = args{1}; ffile = args{2}; afile = args{3}; out = args{4}; what = args{5};
here = pwd; cd(gpml); startup; cd(here);
more off; warning('off', 'all');

function [soc, X] = read_features(f)
  fid = fopen(f); fgetl(fid); c = textscan(fid, ['%s' repmat(' %f', 1, 10)], 'Delimiter', ','); fclose(fid);
  soc = c{1}; X = cell2mat(c(3:11));
end
function y = read_labels(f, soc)
  % rank,probability,label,soc,title,page : the first four fields hold no comma
  y = zeros(numel(soc), 1); fid = fopen(f); fgetl(fid);
  while true
    l = fgetl(fid); if ~ischar(l), break; end
    p = strsplit(l, ',', 'CollapseDelimiters', false);
    if ~isempty(p{3}), y(strcmp(soc, p{4})) = 2 * str2double(p{3}) - 1; end
  end
  fclose(fid);
end
function [hyp, nlml, all] = fit(X, y, cov, starts, evals)
  nlml = Inf; hyp = []; all = [];
  for s = 1:size(starts, 1)
    clear infEP; h.cov = starts(s, :)'; h.mean = []; h.lik = [];
    try
      h = minimize(h, @gp, -evals, @infEP, @meanZero, cov, @likLogistic, X, y);
      clear infEP; v = gp(h, @infEP, @meanZero, cov, @likLogistic, X, y);
    catch e
      v = NaN;
    end
    all = [all; v h.cov'];
    if v < nlml, nlml = v; hyp = h; end
  end
end
function p = prob(hyp, cov, X, y, Z)
  clear infEP; m = gp(hyp, @infEP, @meanZero, cov, @likLogistic, X, y, Z);
  p = (m + 1) / 2;                       % mean of the label (-1, 1), averaged over f
end
function a = auc(p, y)
  a = 0; P = p(y > 0); N = p(y < 0);
  for i = 1:numel(P), a = a + sum(P(i) > N) + .5 * sum(P(i) == N); end
  a = a / (numel(P) * numel(N));
end
function s = grid2(ells, sfs, d)
  s = []; for e = ells, for f = sfs, s = [s; repmat(log(e), 1, d) log(f)]; end, end
end

[soc, X] = read_features(ffile); y = read_labels(afile, soc); L = y ~= 0;
printf('occupations %d, labelled 1: %d, labelled 0: %d\n', numel(y), sum(y > 0), sum(y < 0));
rand('twister', 276); randn('twister', 276);
ells = [10 30 100 300]; sfs = [1 5];
Xs = bsxfun(@rdivide, bsxfun(@minus, X, mean(X)), std(X));

if strcmp(what, 'predict')
  spec = {'main', {@covSEiso}, X, grid2(ells, sfs, 1); ...
          'ard', {@covSEard}, X, grid2(ells, sfs, 9); ...
          'standardised', {@covSEiso}, Xs, grid2(ells / 15, sfs, 1)};
  if numel(args) > 5, spec = spec(1, :); spec{1} = args{6}; end      % other features, main specification
  for k = 1:size(spec, 1)
    [name, cov, Z, st] = spec{k, :};
    [h, v, all] = fit(Z(L, :), y(L), cov, st, 200);
    printf('%s: negative log marginal likelihood %.4f, log hyperparameters %s\n', name, v, mat2str(h.cov', 5));
    disp([all(:, 1) all(:, 2:end)]);
    p = prob(h, cov, Z(L, :), y(L), Z);
    fid = fopen(fullfile(out, ['probabilities_' name '.csv']), 'w'); fprintf(fid, 'soc,probability\n');
    for i = 1:numel(p), fprintf(fid, '%s,%.8f\n', soc{i}, p(i)); end; fclose(fid);
    fid = fopen(fullfile(out, ['hyperparameters_' name '.txt']), 'w'); fprintf(fid, '%.10g\n', h.cov); fclose(fid);
  end
else
  % Table 2: one hundred random halves of the labelled occupations, train on one half, score on the other
  Z = X(L, :); t = y(L); n = numel(t);
  spec = {'exponentiated quadratic', {@covSEiso}, log([30 1]); 'rational quadratic', {@covRQiso}, log([30 1 1]); ...
          'linear', {@covScale, {@covLIN}}, log(.01)};       % f = w'x, one scale for all weights, no constant
  R = nan(100, 2, 3);
  for r = 1:100
    q = randperm(n); tr = q(1:n/2); te = q(n/2+1:end);
    for k = 1:3
      h = fit(Z(tr, :), t(tr), spec{k, 2}, spec{k, 3}, 60);
      if isempty(h), continue; end
      p = prob(h, spec{k, 2}, Z(tr, :), t(tr), Z(te, :));
      R(r, :, k) = [auc(p, t(te)), sum(log(p(t(te) > 0))) + sum(log(1 - p(t(te) < 0)))];
    end
  end
  fid = fopen(fullfile(out, 'table2.csv'), 'w');
  fprintf(fid, 'model,auc,log_likelihood_per_split,log_likelihood_sum_over_splits,splits_run\n');
  for k = 1:3
    ok = ~isnan(R(:, 1, k)); m = mean(R(ok, :, k), 1);
    fprintf(fid, '%s,%.4f,%.3f,%.1f,%d\n', spec{k, 1}, m(1), m(2), sum(R(ok, 2, k)), sum(ok));
  end
  fclose(fid);
end
